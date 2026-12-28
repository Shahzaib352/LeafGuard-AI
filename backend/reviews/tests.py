"""Tests for expert review: ET-09, ER-01, ER-02, ER-03, ER-05."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase
from rest_framework.test import APIClient

from audit.models import AuditLog
from farms.models import Crop, Disease
from scans.models import Scan

from .models import Notification, ReviewCase

User = get_user_model()


class ReviewTests(TestCase):
    def setUp(self):
        self.farmer = User.objects.create_user(email="f@test.com", password="x", full_name="Farmer One", is_email_verified=True)
        self.other = User.objects.create_user(email="o@test.com", password="x", full_name="Other", is_email_verified=True)
        self.expert = User.objects.create_user(email="e@test.com", password="x", full_name="Dr Expert", role="expert", is_email_verified=True)
        self.wheat = Crop.objects.get(code="wheat")
        self.rice = Crop.objects.get(code="rice")
        self.yellow = Disease.objects.get(crop=self.wheat, code="yellow_rust")
        self.brown = Disease.objects.get(crop=self.wheat, code="brown_rust")
        self.blast = Disease.objects.filter(crop=self.rice).first()
        self.f = APIClient(); self.f.force_authenticate(self.farmer)
        self.e = APIClient(); self.e.force_authenticate(self.expert)

    def scan(self, status="analysed", disease=None, confidence="0.9100", crop=None, owner=None):
        return Scan.objects.create(
            owner=owner or self.farmer, image="scans/x.jpg", crop=crop or self.wheat, status=status,
            disease=disease if disease is not None else (self.yellow if status == "analysed" else None),
            confidence=Decimal(confidence),
        )

    def request_review(self, scan, note="Spots spread fast"):
        return self.f.post(f"/api/scans/{scan.id}/review/", {"note": note}, format="json")

    # ET-09
    def test_user_requests_review_and_sees_it_waiting(self):
        scan = self.scan()
        reply = self.request_review(scan)
        self.assertEqual(reply.status_code, 201, reply.content)
        review = self.f.get(f"/api/scans/{scan.id}/").json()["review"]
        self.assertEqual((review["status"], review["farmer_note"]), ("waiting", "Spots spread fast"))

    def test_only_one_request_per_scan(self):
        scan = self.scan()
        self.request_review(scan)
        self.assertEqual(self.request_review(scan).status_code, 409)

    def test_scan_without_result_cannot_be_sent(self):
        for state in ("pending", "not_leaf", "poor_quality", "unsupported"):
            self.assertEqual(self.request_review(self.scan(status=state, disease=None)).status_code, 400, state)

    def test_cannot_request_review_of_someone_elses_scan(self):
        self.assertEqual(self.request_review(self.scan(owner=self.other)).status_code, 404)

    def test_expert_cannot_request_reviews(self):
        reply = self.e.post(f"/api/scans/{self.scan().id}/review/", {}, format="json")
        self.assertEqual(reply.status_code, 403)

    # ER-01
    def test_queue_lists_waiting_cases_uncertain_first(self):
        sure = self.scan(); unsure = self.scan(status="uncertain", confidence="0.4500")
        self.request_review(sure); self.request_review(unsure)
        results = self.e.get("/api/expert/cases/").json()["results"]
        self.assertEqual([c["scan"]["id"] for c in results], [unsure.id, sure.id])
        self.assertTrue(results[0]["low_confidence"])
        self.assertNotIn("email", str(results[0]))

    def test_queue_filters(self):
        self.request_review(self.scan())
        self.request_review(self.scan(status="uncertain", confidence="0.4"))
        self.request_review(self.scan(crop=self.rice, disease=self.blast))
        count = lambda q: self.e.get(f"/api/expert/cases/?{q}").json()["count"]
        self.assertEqual(count(f"crop={self.rice.id}"), 1)
        self.assertEqual(count("confidence=low"), 1)
        self.assertEqual(count("confidence=high"), 2)
        self.assertEqual(count("status=reviewed"), 0)

    def test_users_cannot_see_the_queue(self):
        self.assertEqual(self.f.get("/api/expert/cases/").status_code, 403)

    # ER-02
    def test_case_detail_has_image_prediction_and_note(self):
        scan = self.scan(); self.request_review(scan)
        case = ReviewCase.objects.get(scan=scan)
        data = self.e.get(f"/api/expert/cases/{case.id}/").json()
        self.assertEqual(data["scan"]["disease_detail"]["code"], "yellow_rust")
        self.assertEqual(data["scan"]["confidence"], "0.9100")
        self.assertEqual(data["scan"]["crop_detail"]["code"], "wheat")
        self.assertTrue(data["scan"]["image_url"].endswith("x.jpg"))
        self.assertEqual((data["farmer_note"], data["farmer_name"]), ("Spots spread fast", "Farmer One"))

    # ER-03 + ER-05
    def decide(self, scan, **body):
        self.request_review(scan)
        case = ReviewCase.objects.get(scan=scan)
        return self.e.post(f"/api/expert/cases/{case.id}/decision/", body, format="json")

    def test_confirm_notifies_and_emails_the_user(self):
        scan = self.scan()
        reply = self.decide(scan, decision="confirmed", reason="Typical yellow stripes")
        self.assertEqual(reply.status_code, 200, reply.content)
        review = self.f.get(f"/api/scans/{scan.id}/").json()["review"]
        self.assertEqual((review["status"], review["decision"], review["expert_name"]), ("reviewed", "confirmed", "Dr Expert"))
        self.assertEqual(review["disease_detail"]["code"], "yellow_rust")
        notes = self.f.get("/api/notifications/").json()
        self.assertEqual((notes["unread"], notes["results"][0]["scan"]), (1, scan.id))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(f"/scans/{scan.id}", mail.outbox[0].body)
        self.assertTrue(AuditLog.objects.filter(action="review_done").exists())

    def test_correct_to_another_disease(self):
        scan = self.scan()
        self.decide(scan, decision="corrected", disease=self.brown.id, reason="Round brown pustules")
        case = ReviewCase.objects.get(scan=scan)
        self.assertEqual((case.disease, case.reason), (self.brown, "Round brown pustules"))
        scan.refresh_from_db()
        self.assertEqual(scan.disease, self.yellow)  # the AI result is kept for the side-by-side view

    def test_correct_to_healthy(self):
        scan = self.scan()
        self.assertEqual(self.decide(scan, decision="corrected", is_healthy=True, reason="Only dust").status_code, 200)
        self.assertTrue(ReviewCase.objects.get(scan=scan).is_healthy)

    def test_reason_is_required(self):
        self.assertEqual(self.decide(self.scan(), decision="confirmed", reason="").status_code, 400)

    def test_disease_must_belong_to_the_crop(self):
        reply = self.decide(self.scan(), decision="corrected", disease=self.blast.id, reason="x")
        self.assertEqual(reply.status_code, 400)

    def test_mismatch_allows_the_crop_the_photo_looks_like(self):
        scan = self.scan(crop=self.wheat, disease=self.yellow)
        scan.crop_mismatch, scan.predicted_crop = True, self.rice
        scan.save()
        reply = self.decide(scan, decision="corrected", disease=self.blast.id, reason="It is a rice leaf")
        self.assertEqual(reply.status_code, 200, reply.content)

    def test_uncertain_result_cannot_be_confirmed(self):
        reply = self.decide(self.scan(status="uncertain", disease=None), decision="confirmed", reason="x")
        self.assertEqual(reply.status_code, 400)

    def test_case_is_reviewed_only_once(self):
        scan = self.scan()
        self.decide(scan, decision="confirmed", reason="ok")
        case = ReviewCase.objects.get(scan=scan)
        again = self.e.post(f"/api/expert/cases/{case.id}/decision/", {"decision": "confirmed", "reason": "x"}, format="json")
        self.assertEqual(again.status_code, 409)

    def test_mark_notifications_read(self):
        scan = self.scan()
        self.decide(scan, decision="confirmed", reason="ok")
        self.f.post("/api/notifications/read/", {}, format="json")
        self.assertEqual(self.f.get("/api/notifications/").json()["unread"], 0)

    def test_others_do_not_get_the_notification(self):
        self.decide(self.scan(), decision="confirmed", reason="ok")
        c = APIClient(); c.force_authenticate(self.other)
        self.assertEqual(c.get("/api/notifications/").json()["unread"], 0)

    def test_deleting_the_scan_removes_the_case(self):
        scan = self.scan(); self.request_review(scan)
        scan.delete()
        self.assertEqual(ReviewCase.objects.count(), 0)
        self.assertEqual(Notification.objects.count(), 0)

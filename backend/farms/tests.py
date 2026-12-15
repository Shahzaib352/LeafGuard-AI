"""Tests for crops, farms and fields (FM-01, FM-02)."""

import datetime
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import AreaUnit, Crop, Farm, Field, to_acres

User = get_user_model()
PASSWORD = "Harvest@2026"


def make_account(email, role=User.Role.USER, **extra):
    return User.objects.create_user(
        email=email, password=PASSWORD, full_name="Test Person", role=role, is_email_verified=True, **extra
    )


class AreaConversionTests(TestCase):
    def test_units_convert_to_acres(self):
        self.assertEqual(to_acres(Decimal("1"), AreaUnit.ACRE), Decimal("1.0000"))
        self.assertEqual(to_acres(Decimal("8"), AreaUnit.KANAL), Decimal("1.0000"))
        self.assertEqual(to_acres(Decimal("160"), AreaUnit.MARLA), Decimal("1.0000"))
        self.assertEqual(to_acres(Decimal("43560"), AreaUnit.SQUARE_FEET), Decimal("1.0000"))
        self.assertEqual(to_acres(Decimal("4"), AreaUnit.KANAL), Decimal("0.5000"))


class CropListTests(TestCase):
    def test_six_supported_crops_are_listed(self):
        client = APIClient()
        client.force_authenticate(make_account("u@example.com"))
        response = client.get("/api/crops/")
        self.assertEqual(response.status_code, 200)
        codes = [c["code"] for c in response.json()]
        self.assertEqual(codes, ["wheat", "rice", "cotton", "sugarcane", "maize", "mango"])
        self.assertEqual(response.json()[0]["name_ur"], "گندم")

    def test_inactive_crop_is_hidden(self):
        Crop.objects.filter(code="mango").update(is_active=False)
        client = APIClient()
        client.force_authenticate(make_account("u@example.com"))
        codes = [c["code"] for c in client.get("/api/crops/").json()]
        self.assertNotIn("mango", codes)

    def test_signed_out_is_refused(self):
        self.assertEqual(APIClient().get("/api/crops/").status_code, 401)


class FarmTests(TestCase):
    def setUp(self):
        self.user = make_account("farmer@example.com")
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def test_create_and_list_farm(self):
        response = self.client.post("/api/farms/", {"name": "  Green Acres ", "area_or_village": "Chak 12"}, format="json")
        self.assertEqual(response.status_code, 201, response.json())
        self.assertEqual(response.json()["name"], "Green Acres")
        listed = self.client.get("/api/farms/").json()
        self.assertEqual(len(listed), 1)
        self.assertEqual(listed[0]["field_count"], 0)
        self.assertEqual(listed[0]["total_acres"], "0.00")

    def test_name_required(self):
        response = self.client.post("/api/farms/", {"name": "   "}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn(response.json()["error_codes"]["name"][0], ("farm_name_required", "blank"))

    def test_duplicate_name_for_same_owner_refused(self):
        Farm.objects.create(owner=self.user, name="Home Farm")
        response = self.client.post("/api/farms/", {"name": "home farm"}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error_codes"]["name"], ["farm_name_taken"])

    def test_same_name_allowed_for_different_owners(self):
        Farm.objects.create(owner=make_account("other@example.com"), name="Home Farm")
        response = self.client.post("/api/farms/", {"name": "Home Farm"}, format="json")
        self.assertEqual(response.status_code, 201)

    def test_rename_keeping_same_name_is_fine(self):
        farm = Farm.objects.create(owner=self.user, name="Home Farm")
        response = self.client.patch(f"/api/farms/{farm.id}/", {"name": "Home Farm", "area_or_village": "Okara"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["area_or_village"], "Okara")

    def test_other_users_farm_is_not_found(self):
        other_farm = Farm.objects.create(owner=make_account("other@example.com"), name="Theirs")
        self.assertEqual(self.client.get(f"/api/farms/{other_farm.id}/").status_code, 404)
        self.assertEqual(self.client.patch(f"/api/farms/{other_farm.id}/", {"name": "Mine"}, format="json").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/farms/{other_farm.id}/").status_code, 404)
        self.assertEqual(self.client.get(f"/api/farms/{other_farm.id}/fields/").status_code, 404)
        self.assertEqual(self.client.get("/api/farms/").json(), [])

    def test_delete_farm_removes_its_fields(self):
        farm = Farm.objects.create(owner=self.user, name="Home Farm")
        Field.objects.create(farm=farm, name="North", crop=Crop.objects.get(code="wheat"),
                             area_value=Decimal("2"), planting_date=datetime.date(2026, 11, 1))
        self.assertEqual(self.client.delete(f"/api/farms/{farm.id}/").status_code, 204)
        self.assertFalse(Field.objects.exists())

    def test_put_is_not_allowed(self):
        farm = Farm.objects.create(owner=self.user, name="Home Farm")
        self.assertEqual(self.client.put(f"/api/farms/{farm.id}/", {"name": "X"}, format="json").status_code, 405)

    def test_experts_and_admins_cannot_use_farms(self):
        for account in (make_account("expert@example.com", role=User.Role.EXPERT),
                        User.objects.create_superuser(email="admin@example.com", password=PASSWORD, full_name="Admin")):
            client = APIClient()
            client.force_authenticate(account)
            self.assertEqual(client.get("/api/farms/").status_code, 403)
            self.assertEqual(client.post("/api/farms/", {"name": "X"}, format="json").status_code, 403)

    def test_signed_out_is_refused(self):
        self.assertEqual(APIClient().get("/api/farms/").status_code, 401)


class FieldTests(TestCase):
    def setUp(self):
        self.user = make_account("farmer@example.com")
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        self.farm = Farm.objects.create(owner=self.user, name="Home Farm")
        self.wheat = Crop.objects.get(code="wheat")
        self.rice = Crop.objects.get(code="rice")

    def payload(self, **changes):
        data = {"name": "North Plot", "crop": self.wheat.id, "area_value": "2.5", "area_unit": "acre",
                "planting_date": "2026-11-15", "village": "Chak 12"}
        data.update(changes)
        return data

    def add(self, **changes):
        return self.client.post(f"/api/farms/{self.farm.id}/fields/", self.payload(**changes), format="json")

    def test_add_field(self):
        response = self.add()
        self.assertEqual(response.status_code, 201, response.json())
        body = response.json()
        self.assertEqual(body["crop_detail"]["code"], "wheat")
        self.assertEqual(body["area_acres"], "2.5000")
        self.assertIsNone(body["latitude"])

    def test_field_in_kanal_counts_in_farm_total(self):
        self.add(area_value="16", area_unit="kanal")
        self.add(name="South", area_value="80", area_unit="marla")
        farm = self.client.get(f"/api/farms/{self.farm.id}/").json()
        self.assertEqual(farm["field_count"], 2)
        self.assertEqual(farm["total_acres"], "2.50")
        self.assertEqual(len(farm["field_list"]), 2)

    def test_area_must_be_positive(self):
        for value in ("0", "-3"):
            response = self.add(area_value=value)
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.json()["error_codes"]["area_value"], ["area_not_positive"])

    def test_tiny_area_refused(self):
        response = self.add(area_value="0.01", area_unit="sq_ft")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error_codes"]["area_value"], ["area_not_positive"])

    def test_huge_area_refused(self):
        response = self.add(area_value="200000")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error_codes"]["area_value"], ["area_too_large"])

    def test_unknown_unit_refused(self):
        response = self.add(area_unit="hectare")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error_codes"]["area_unit"], ["invalid_choice"])

    def test_crop_required_and_must_be_active(self):
        data = self.payload()
        del data["crop"]
        response = self.client.post(f"/api/farms/{self.farm.id}/fields/", data, format="json")
        self.assertEqual(response.json()["error_codes"]["crop"], ["required"])
        Crop.objects.filter(code="mango").update(is_active=False)
        response = self.add(crop=Crop.objects.get(code="mango").id)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error_codes"]["crop"], ["does_not_exist"])

    def test_planting_date_required_and_in_range(self):
        data = self.payload()
        del data["planting_date"]
        response = self.client.post(f"/api/farms/{self.farm.id}/fields/", data, format="json")
        self.assertEqual(response.json()["error_codes"]["planting_date"], ["required"])
        far_future = (timezone.localdate() + datetime.timedelta(days=400)).isoformat()
        response = self.add(planting_date=far_future)
        self.assertEqual(response.json()["error_codes"]["planting_date"], ["planting_date_out_of_range"])
        response = self.add(planting_date="1980-01-01")
        self.assertEqual(response.json()["error_codes"]["planting_date"], ["planting_date_out_of_range"])

    def test_location_is_rounded_to_about_1_km(self):
        response = self.add(latitude=31.520369, longitude=74.358749)
        self.assertEqual(response.status_code, 201, response.json())
        field = Field.objects.get()
        self.assertEqual(field.latitude, Decimal("31.52"))
        self.assertEqual(field.longitude, Decimal("74.36"))
        self.assertEqual(response.json()["latitude"], 31.52)

    def test_location_needs_both_numbers(self):
        response = self.add(latitude=31.5)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error_codes"]["latitude"], ["location_incomplete"])

    def test_location_out_of_range_refused(self):
        response = self.add(latitude=95, longitude=74)
        self.assertEqual(response.json()["error_codes"]["latitude"], ["location_invalid"])

    def test_location_can_be_cleared(self):
        field_id = self.add(latitude=31.52, longitude=74.36).json()["id"]
        response = self.client.patch(f"/api/fields/{field_id}/", {"latitude": None, "longitude": None}, format="json")
        self.assertEqual(response.status_code, 200, response.json())
        self.assertIsNone(Field.objects.get().latitude)

    def test_edit_field_recomputes_acres(self):
        field_id = self.add().json()["id"]
        response = self.client.patch(f"/api/fields/{field_id}/", {"area_value": "8", "area_unit": "kanal", "crop": self.rice.id}, format="json")
        self.assertEqual(response.status_code, 200, response.json())
        self.assertEqual(response.json()["area_acres"], "1.0000")
        self.assertEqual(response.json()["crop_detail"]["code"], "rice")

    def test_delete_field(self):
        field_id = self.add().json()["id"]
        self.assertEqual(self.client.delete(f"/api/fields/{field_id}/").status_code, 204)
        self.assertFalse(Field.objects.exists())

    def test_cannot_move_field_to_another_farm(self):
        other = Farm.objects.create(owner=self.user, name="Second")
        field_id = self.add().json()["id"]
        self.client.patch(f"/api/fields/{field_id}/", {"farm": other.id}, format="json")
        self.assertEqual(Field.objects.get().farm, self.farm)

    def test_other_users_field_is_not_found(self):
        field_id = self.add().json()["id"]
        stranger = APIClient()
        stranger.force_authenticate(make_account("other@example.com"))
        self.assertEqual(stranger.get(f"/api/fields/{field_id}/").status_code, 404)
        self.assertEqual(stranger.patch(f"/api/fields/{field_id}/", {"name": "Mine"}, format="json").status_code, 404)
        self.assertEqual(stranger.delete(f"/api/fields/{field_id}/").status_code, 404)
        self.assertEqual(stranger.post(f"/api/farms/{self.farm.id}/fields/", self.payload(), format="json").status_code, 404)

    def test_crop_in_use_cannot_be_deleted(self):
        self.add()
        from django.db.models import ProtectedError
        with self.assertRaises(ProtectedError):
            self.wheat.delete()

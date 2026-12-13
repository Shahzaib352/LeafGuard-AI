// Shows a saved number (+923001234567) the way people write it: 0300 1234567.
export function formatPhone(phone) {
  const match = /^\+92(3\d{2})(\d{7})$/.exec(phone || "");
  return match ? `0${match[1]} ${match[2]}` : phone || "";
}

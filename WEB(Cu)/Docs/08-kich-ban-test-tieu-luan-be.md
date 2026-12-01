## Test flow Swagger

1. **Login** `sv01@student.bdu.edu.vn` / `Password@123` → lấy access token
2. `GET /essay/sections` → thấy lớp ITE401-01, `is_registration_open=true`
3. `GET /essay/groups/me?section_id=1` → thấy nhóm "Nhóm 1" (seed sẵn)
4. `POST /essay/groups` → **lỗi `ALREADY_IN_GROUP`** (SV001 đã ở nhóm) — đúng
5. Login `sv05@student.bdu.edu.vn` → `GET /essay/sections` → lớp ITE401-02 `is_registration_open=false` → `POST /essay/registrations` → **lỗi `REGISTRATION_CLOSED`** — đúng
6. Login lại `sv01` → `POST /essay/registrations` `{section_id:1, topic_title:"...", description:"..."}` → **lỗi `ALREADY_REGISTERED`** (nhóm đã có hồ sơ APPROVED) — đúng
7. Login `gv01` → `GET /essay/registrations?status=PENDING` → thấy hồ sơ SV004
8. `POST /essay/registrations/{id}/review` `{decision:"REJECTED", reason:"Cần bổ sung"}` → OK
9. Login `sv04` → `GET /essay/registrations` → thấy `can_resubmit=true`
10. `PUT /essay/registrations/{id}` `{topic_title:"...", description:"..."}` → OK, về PENDING
11. Login `gv01` → `POST /essay/registrations/{id}/review` `{decision:"APPROVED"}` → OK
12. **Ca lỗi:** `gv02` duyệt hồ sơ lớp GV001 → `NOT_SECTION_LECTURER`. SV thường thêm thành viên khi không phải leader → `NOT_GROUP_LEADER`. Gửi review thiếu `reason` khi REJECTED → Pydantic 422.

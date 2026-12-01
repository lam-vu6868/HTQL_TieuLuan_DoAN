/** Service gọi API Tiểu luận (khớp BE/app/routers/essay.py). */
import { api } from "@/services/axiosClient";

const unwrap = (res) => res.data.data;

export const essayService = {
  listSections: () => api.get("/essay/sections").then(unwrap),
  updateSectionConfig: (sectionId, body) =>
    api.put(`/essay/sections/${sectionId}/config`, body).then(unwrap),

  getMyGroup: (sectionId) =>
    api.get("/essay/groups/me", { params: { section_id: sectionId } }).then(unwrap),
  createGroup: (body) => api.post("/essay/groups", body).then(unwrap),
  addMember: (groupId, studentCode) =>
    api.post(`/essay/groups/${groupId}/members`, { student_code: studentCode }).then(unwrap),

  listRegistrations: (params = {}) =>
    api.get("/essay/registrations", { params }).then(unwrap),
  submitRegistration: (body) => api.post("/essay/registrations", body).then(unwrap),
  resubmitRegistration: (registrationId, body) =>
    api.put(`/essay/registrations/${registrationId}`, body).then(unwrap),
  reviewRegistration: (registrationId, body) =>
    api.post(`/essay/registrations/${registrationId}/review`, body).then(unwrap),
};

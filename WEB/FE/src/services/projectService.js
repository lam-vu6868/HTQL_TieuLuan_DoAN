/** Service gọi API Đồ án tốt nghiệp (khớp BE/app/routers/project.py). */
import { api } from "@/services/axiosClient";

const unwrap = (res) => res.data.data;

export const projectService = {
  listPeriods: () => api.get("/project/periods").then(unwrap),
  listLecturers: () => api.get("/project/lecturers").then(unwrap),

  listRegistrations: (params = {}) =>
    api.get("/project/registrations", { params }).then(unwrap),
  submitRegistration: (body) => api.post("/project/registrations", body).then(unwrap),
  resubmitRegistration: (registrationId, body) =>
    api.put(`/project/registrations/${registrationId}`, body).then(unwrap),
  reviewRegistration: (registrationId, body) =>
    api.post(`/project/registrations/${registrationId}/review`, body).then(unwrap),

  listAssignments: (params = {}) =>
    api.get("/project/assignments", { params }).then(unwrap),
};

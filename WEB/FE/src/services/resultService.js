/** Service gọi API Nhận xét, Chấm điểm, Công bố & Thống kê (khớp BE/app/routers/result.py). */
import { api } from "@/services/axiosClient";

const unwrap = (res) => res.data.data;

export const resultService = {
  listSubmissions: (registrationId) =>
    api.get("/results/submissions", { params: { registration_id: registrationId } }).then(unwrap),
  giveFeedback: (submissionId, feedback) =>
    api.put(`/results/submissions/${submissionId}/feedback`, { feedback }).then(unwrap),

  getGrading: (registrationId) =>
    api.get(`/results/registrations/${registrationId}`).then(unwrap),
  submitScores: (registrationId, body) =>
    api.put(`/results/registrations/${registrationId}/scores`, body).then(unwrap),
  updateThreshold: (registrationId, passThreshold) =>
    api
      .patch(`/results/registrations/${registrationId}/threshold`, {
        pass_threshold: passThreshold,
      })
      .then(unwrap),

  listPendingPublication: () => api.get("/results/pending-publication").then(unwrap),
  publishResults: (registrationId) =>
    api.post(`/results/registrations/${registrationId}/publish`).then(unwrap),

  listMyResults: () => api.get("/results/me").then(unwrap),
  listScopes: () => api.get("/results/scopes").then(unwrap),
  getStatistics: (registrationType, scopeId) =>
    api
      .get("/results/statistics", {
        params: { registration_type: registrationType, scope_id: scopeId },
      })
      .then(unwrap),
};

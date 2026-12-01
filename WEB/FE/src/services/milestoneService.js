/** Service gọi API Mốc nộp Đồ án (khớp BE/app/routers/milestone.py). */
import { api } from "@/services/axiosClient";

const unwrap = (res) => res.data.data;

export const milestoneService = {
  list: (assignmentId) =>
    api
      .get("/milestones", { params: assignmentId ? { assignment_id: assignmentId } : {} })
      .then(unwrap),
  create: (body) => api.post("/milestones", body).then(unwrap),
  update: (milestoneId, body) => api.put(`/milestones/${milestoneId}`, body).then(unwrap),
  remove: (milestoneId) => api.delete(`/milestones/${milestoneId}`).then(unwrap),
};

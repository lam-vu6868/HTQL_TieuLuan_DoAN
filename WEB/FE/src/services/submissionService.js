/** Service gọi API Nộp bài & Tải file (khớp BE/app/routers/submission.py). */
import { api } from "@/services/axiosClient";

const unwrap = (res) => res.data.data;

export const submissionService = {
  listSlots: (registrationId) =>
    api.get("/submissions", { params: { registration_id: registrationId } }).then(unwrap),

  submitFile: ({ registrationId, milestoneId, file }) => {
    const form = new FormData();
    form.append("registration_id", String(registrationId));
    if (milestoneId !== null && milestoneId !== undefined) {
      form.append("milestone_id", String(milestoneId));
    }
    form.append("file", file);
    // Không set Content-Type để trình duyệt tự gắn boundary multipart/form-data
    return api.post("/submissions", form).then(unwrap);
  },

  downloadFile: async (submissionId, fallbackFilename = "report.pdf") => {
    const res = await api.get(`/submissions/${submissionId}/download`, {
      responseType: "blob",
    });
    const url = window.URL.createObjectURL(res.data);
    const link = document.createElement("a");
    link.href = url;
    link.download = fallbackFilename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  },
};

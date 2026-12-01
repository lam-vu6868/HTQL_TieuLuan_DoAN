/** Trang Bài nộp & Chấm điểm của Giảng viên: tải file, nhận xét bài nộp, nhập điểm (chung/riêng) & ngưỡng đạt. */
import { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ClipboardList, Download, MessageSquare, Save } from "lucide-react";
import { toast } from "sonner";

import Badge from "@/components/ui/Badge";
import Button from "@/components/ui/Button";
import Card from "@/components/ui/Card";
import DataTable from "@/components/ui/DataTable";
import EmptyState from "@/components/ui/EmptyState";
import ErrorState from "@/components/ui/ErrorState";
import Input from "@/components/ui/Input";
import Modal from "@/components/ui/Modal";
import PageHeader from "@/components/ui/PageHeader";
import Select from "@/components/ui/Select";
import Spinner from "@/components/ui/Spinner";
import Textarea from "@/components/ui/Textarea";
import { essayService } from "@/services/essayService";
import { projectService } from "@/services/projectService";
import { resultService } from "@/services/resultService";
import { submissionService } from "@/services/submissionService";
import { getErrorMessage } from "@/utils/error";
import { formatDateTime } from "@/utils/format";

export default function LecturerSubmissionsPage() {
  const qc = useQueryClient();
  const [selectedRegId, setSelectedRegId] = useState("");

  // Nhận xét bài nộp
  const [feedbackTarget, setFeedbackTarget] = useState(null);
  const [feedbackText, setFeedbackText] = useState("");

  // Nhập điểm & ngưỡng đạt
  const [sharedScore, setSharedScore] = useState("");
  const [individualScores, setIndividualScores] = useState({});
  const [thresholdVal, setThresholdVal] = useState("");

  // Danh sách hồ sơ đã duyệt thuộc quyền GV
  const essayRegsQ = useQuery({
    queryKey: ["essay", "registrations", "lecturer", "APPROVED"],
    queryFn: () => essayService.listRegistrations({ status: "APPROVED" }),
  });
  const projectRegsQ = useQuery({
    queryKey: ["project", "registrations", "lecturer", "APPROVED"],
    queryFn: () => projectService.listRegistrations({ status: "APPROVED" }),
  });

  const approvedRegs = [
    ...(essayRegsQ.data ?? []).map((r) => ({
      id: r.id,
      label: `[Tiểu luận] ${r.topic_title} — ${r.group_name ?? r.submitter.full_name}`,
    })),
    ...(projectRegsQ.data ?? []).map((r) => ({
      id: r.id,
      label: `[Đồ án] ${r.topic_title} — ${r.submitter.student_code} ${r.submitter.full_name}`,
    })),
  ];

  const activeRegId = selectedRegId || (approvedRegs[0] ? String(approvedRegs[0].id) : "");

  const slotsQ = useQuery({
    queryKey: ["submissions", "slots", activeRegId],
    queryFn: () => submissionService.listSlots(Number(activeRegId)),
    enabled: !!activeRegId,
  });

  const gradingQ = useQuery({
    queryKey: ["results", "grading", activeRegId],
    queryFn: () => resultService.getGrading(Number(activeRegId)),
    enabled: !!activeRegId,
  });

  // Đồng bộ giá trị input khi đổi hồ sơ hoặc nhận dữ liệu mới
  useEffect(() => {
    const g = gradingQ.data;
    if (!g) return;
    setThresholdVal(String(g.pass_threshold ?? "4.00"));
    const firstScore = g.students?.[0]?.score;
    setSharedScore(firstScore !== null && firstScore !== undefined ? String(firstScore) : "");
    const map = {};
    for (const s of g.students ?? []) {
      map[s.student_id] = s.score !== null && s.score !== undefined ? String(s.score) : "";
    }
    setIndividualScores(map);
  }, [gradingQ.data]);

  const feedbackMut = useMutation({
    mutationFn: ({ subId, text }) => resultService.giveFeedback(subId, text),
    onSuccess: () => {
      toast.success("Đã lưu nhận xét bài nộp");
      qc.invalidateQueries({ queryKey: ["submissions", "slots", activeRegId] });
      setFeedbackTarget(null);
      setFeedbackText("");
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const scoreMut = useMutation({
    mutationFn: ({ regId, body }) => resultService.submitScores(regId, body),
    onSuccess: () => {
      toast.success("Lưu điểm thành công");
      qc.invalidateQueries({ queryKey: ["results", "grading", activeRegId] });
      qc.invalidateQueries({ queryKey: ["results", "pending"] });
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const thresholdMut = useMutation({
    mutationFn: ({ regId, val }) => resultService.updateThreshold(regId, val),
    onSuccess: () => {
      toast.success("Đã cập nhật ngưỡng đạt Đồ án");
      qc.invalidateQueries({ queryKey: ["results", "grading", activeRegId] });
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const handleDownload = async (sub) => {
    try {
      await submissionService.downloadFile(sub.id, sub.original_filename);
    } catch (err) {
      toast.error(getErrorMessage(err, "Không thể tải file"));
    }
  };

  const handleSaveScores = (e) => {
    e.preventDefault();
    const g = gradingQ.data;
    if (!g) return;

    const isSharedMode =
      g.registration_type === "PROJECT" || g.grading_mode === "SHARED" || g.students.length === 1;

    if (isSharedMode) {
      if (sharedScore === "") {
        toast.error("Vui lòng nhập điểm (0 đến 10)");
        return;
      }
      scoreMut.mutate({ regId: g.registration_id, body: { shared_score: Number(sharedScore) } });
      return;
    }

    const list = g.students
      .filter((s) => individualScores[s.student_id] !== "" && individualScores[s.student_id] !== undefined)
      .map((s) => ({
        student_id: s.student_id,
        score: Number(individualScores[s.student_id]),
      }));
    if (list.length === 0) {
      toast.error("Vui lòng nhập ít nhất 1 điểm sinh viên");
      return;
    }
    scoreMut.mutate({ regId: g.registration_id, body: { scores: list } });
  };

  const g = gradingQ.data;
  const isSharedMode =
    g && (g.registration_type === "PROJECT" || g.grading_mode === "SHARED" || g.students.length === 1);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Bài nộp & Chấm điểm"
        description="Tải bài nộp, ghi nhận xét tiến độ và nhập điểm cho các hồ sơ đã duyệt"
      />

      {(essayRegsQ.isLoading || projectRegsQ.isLoading) && <Spinner />}
      {(essayRegsQ.isError || projectRegsQ.isError) && (
        <ErrorState
          message={getErrorMessage(essayRegsQ.error || projectRegsQ.error)}
          onRetry={() => {
            essayRegsQ.refetch();
            projectRegsQ.refetch();
          }}
        />
      )}

      {!essayRegsQ.isLoading && !projectRegsQ.isLoading && approvedRegs.length === 0 && (
        <EmptyState
          icon={ClipboardList}
          title="Chưa có hồ sơ đã duyệt nào"
          description="Các hồ sơ Tiểu luận và Đồ án sau khi bạn duyệt sẽ xuất hiện ở đây để nhận xét và chấm điểm."
        />
      )}

      {approvedRegs.length > 0 && (
        <Card>
          <Select
            label="Chọn hồ sơ để xem bài nộp & chấm điểm"
            required={false}
            value={activeRegId}
            onChange={(e) => setSelectedRegId(e.target.value)}
            options={approvedRegs.map((r) => ({ value: String(r.id), label: r.label }))}
          />
        </Card>
      )}

      {/* Phần 1: Bài nộp & Nhận xét */}
      {activeRegId && (
        <Card title="Danh sách bài nộp & Nhận xét">
          {slotsQ.isLoading && <Spinner />}
          {slotsQ.isError && (
            <ErrorState message={getErrorMessage(slotsQ.error)} onRetry={slotsQ.refetch} />
          )}
          {slotsQ.data && (
            <DataTable
              rowKey="milestone_name"
              rows={slotsQ.data}
              emptyText="Chưa có mốc nộp nào"
              columns={[
                {
                  key: "milestone_name",
                  header: "Mốc nộp",
                  render: (slot) => (
                    <div>
                      <p className="font-medium text-fg">{slot.milestone_name}</p>
                      <p className="text-xs text-muted">Hạn: {formatDateTime(slot.deadline)}</p>
                    </div>
                  ),
                },
                {
                  key: "submission",
                  header: "File báo cáo",
                  render: (slot) =>
                    slot.submission ? (
                      <div>
                        <p className="font-medium text-fg">{slot.submission.original_filename}</p>
                        <p className="text-xs text-muted">
                          Nộp lúc: {formatDateTime(slot.submission.submitted_at)}{" "}
                          {slot.submission.is_late && <Badge tone="danger">Nộp trễ</Badge>}
                        </p>
                      </div>
                    ) : (
                      <Badge tone={slot.is_overdue ? "danger" : "warning"}>
                        {slot.is_overdue ? "Quá hạn — Chưa nộp" : "Chưa nộp"}
                      </Badge>
                    ),
                },
                {
                  key: "feedback",
                  header: "Nhận xét",
                  render: (slot) =>
                    slot.submission?.feedback ? (
                      <p className="max-w-xs text-sm text-fg">{slot.submission.feedback}</p>
                    ) : (
                      <span className="text-xs text-muted">Chưa có nhận xét</span>
                    ),
                },
                {
                  key: "actions",
                  header: "",
                  className: "text-right",
                  render: (slot) =>
                    slot.submission ? (
                      <div className="inline-flex gap-2">
                        <Button
                          size="sm"
                          variant="secondary"
                          icon={Download}
                          onClick={() => handleDownload(slot.submission)}
                        >
                          Tải
                        </Button>
                        <Button
                          size="sm"
                          icon={MessageSquare}
                          onClick={() => {
                            setFeedbackTarget(slot.submission);
                            setFeedbackText(slot.submission.feedback ?? "");
                          }}
                        >
                          Nhận xét
                        </Button>
                      </div>
                    ) : null,
                },
              ]}
            />
          )}
        </Card>
      )}

      {/* Phần 2: Bảng điểm & Chấm điểm */}
      {activeRegId && (
        <Card
          title="Chấm điểm hồ sơ"
          actions={
            g && (
              <div className="flex flex-wrap items-center gap-2">
                {g.grading_mode && (
                  <Badge tone="info">
                    {g.grading_mode === "SHARED" ? "Chấm chung nhóm" : "Chấm riêng từng SV"}
                  </Badge>
                )}
                <Badge tone={g.is_published ? "success" : "warning"}>
                  {g.is_published ? "Đã công bố (Khóa sửa)" : "Chưa công bố"}
                </Badge>
              </div>
            )
          }
        >
          {gradingQ.isLoading && <Spinner />}
          {gradingQ.isError && (
            <ErrorState message={getErrorMessage(gradingQ.error)} onRetry={gradingQ.refetch} />
          )}

          {g && (
            <div className="space-y-6">
              {/* Chỉnh ngưỡng đạt riêng cho Đồ án */}
              {g.registration_type === "PROJECT" && (
                <div className="flex flex-col gap-4 rounded-lg border border-border bg-bg p-4 sm:flex-row sm:items-end">
                  <Input
                    className="w-48"
                    label="Ngưỡng đạt Đồ án (0–10)"
                    inputType="number"
                    value={thresholdVal}
                    onChange={(e) => setThresholdVal(e.target.value)}
                  />
                  <Button
                    variant="secondary"
                    disabled={g.is_published}
                    loading={thresholdMut.isPending}
                    onClick={() =>
                      thresholdMut.mutate({
                        regId: g.registration_id,
                        val: Number(thresholdVal),
                      })
                    }
                  >
                    Lưu ngưỡng đạt
                  </Button>
                </div>
              )}

              <form onSubmit={handleSaveScores} className="space-y-4">
                {isSharedMode && (
                  <div className="flex flex-col gap-4 sm:flex-row sm:items-end">
                    <Input
                      className="w-56"
                      label={
                        g.registration_type === "ESSAY" && g.students.length > 1
                          ? "Điểm chung cho cả nhóm (0–10)"
                          : "Điểm sinh viên (0–10)"
                      }
                      inputType="number"
                      placeHolder="Ví dụ: 8.5"
                      value={sharedScore}
                      onChange={(e) => setSharedScore(e.target.value)}
                    />
                    <Button
                      type="submit"
                      icon={Save}
                      disabled={g.is_published}
                      loading={scoreMut.isPending}
                    >
                      Lưu điểm
                    </Button>
                  </div>
                )}

                <DataTable
                  rowKey="student_id"
                  rows={g.students}
                  columns={[
                    { key: "student_code", header: "Mã SV" },
                    { key: "full_name", header: "Họ tên" },
                    {
                      key: "score",
                      header: "Điểm",
                      render: (s) =>
                        !isSharedMode && !g.is_published ? (
                          <Input
                            className="w-28"
                            required={false}
                            inputType="number"
                            placeHolder="0 - 10"
                            value={individualScores[s.student_id] ?? ""}
                            onChange={(e) =>
                              setIndividualScores((prev) => ({
                                ...prev,
                                [s.student_id]: e.target.value,
                              }))
                            }
                          />
                        ) : s.score !== null && s.score !== undefined ? (
                          <span className="font-semibold text-fg">{s.score}</span>
                        ) : (
                          <span className="text-xs text-muted">Chưa chấm</span>
                        ),
                    },
                    {
                      key: "is_passed",
                      header: `Kết luận (≥ ${g.pass_threshold})`,
                      render: (s) =>
                        s.is_passed === null ? (
                          <Badge tone="neutral">Chưa chấm</Badge>
                        ) : (
                          <Badge tone={s.is_passed ? "success" : "danger"}>
                            {s.is_passed ? "Đạt" : "Không đạt"}
                          </Badge>
                        ),
                    },
                  ]}
                />

                {!isSharedMode && !g.is_published && (
                  <div className="flex justify-end">
                    <Button type="submit" icon={Save} loading={scoreMut.isPending}>
                      Lưu điểm từng sinh viên
                    </Button>
                  </div>
                )}
              </form>
            </div>
          )}
        </Card>
      )}

      {/* Modal nhận xét bài nộp */}
      <Modal
        open={!!feedbackTarget}
        onClose={() => setFeedbackTarget(null)}
        title="Nhận xét bài nộp"
        size="sm"
        footer={
          <>
            <Button variant="secondary" onClick={() => setFeedbackTarget(null)}>
              Hủy
            </Button>
            <Button
              loading={feedbackMut.isPending}
              onClick={() => {
                if (!feedbackText.trim()) {
                  toast.error("Vui lòng nhập nội dung nhận xét");
                  return;
                }
                feedbackMut.mutate({ subId: feedbackTarget.id, text: feedbackText.trim() });
              }}
            >
              Lưu nhận xét
            </Button>
          </>
        }
      >
        <div className="space-y-4">
          <p className="text-xs text-muted">
            File: <span className="font-medium text-fg">{feedbackTarget?.original_filename}</span>
          </p>
          <Textarea
            label="Nội dung nhận xét"
            placeHolder="Ghi nhận xét cho sinh viên..."
            value={feedbackText}
            onChange={(e) => setFeedbackText(e.target.value)}
          />
        </div>
      </Modal>
    </div>
  );
}

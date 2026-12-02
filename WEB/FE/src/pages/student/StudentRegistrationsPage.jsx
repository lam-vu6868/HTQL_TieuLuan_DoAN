/** Trang Đăng ký đề tài của Sinh viên: gồm 2 tab Tiểu luận (M3) và Đồ án tốt nghiệp (M4). */
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Eye, FileText, Plus, RotateCcw } from "lucide-react";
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
import StatusBadge from "@/components/ui/StatusBadge";
import Textarea from "@/components/ui/Textarea";
import { essayService } from "@/services/essayService";
import { projectService } from "@/services/projectService";
import { getErrorMessage } from "@/utils/error";
import { formatDateTime } from "@/utils/format";

export default function StudentRegistrationsPage() {
  const qc = useQueryClient();
  const [tab, setTab] = useState("ESSAY"); // ESSAY | PROJECT

  // Modal tạo mới / gửi lại
  const [createOpen, setCreateOpen] = useState(false);
  const [resubmitTarget, setResubmitTarget] = useState(null); // { type, row }
  const [detailTarget, setDetailTarget] = useState(null); // { type, row }

  // Form state
  const [scopeId, setScopeId] = useState("");
  const [lecturerId, setLecturerId] = useState("");
  const [topicTitle, setTopicTitle] = useState("");
  const [description, setDescription] = useState("");
  const [formError, setFormError] = useState("");

  // Queries Tiểu luận
  const sectionsQ = useQuery({
    queryKey: ["essay", "sections"],
    queryFn: essayService.listSections,
  });
  const essayRegsQ = useQuery({
    queryKey: ["essay", "registrations"],
    queryFn: () => essayService.listRegistrations(),
  });

  // Queries Đồ án
  const periodsQ = useQuery({
    queryKey: ["project", "periods"],
    queryFn: projectService.listPeriods,
  });
  const lecturersQ = useQuery({
    queryKey: ["project", "lecturers"],
    queryFn: projectService.listLecturers,
  });
  const projectRegsQ = useQuery({
    queryKey: ["project", "registrations"],
    queryFn: () => projectService.listRegistrations(),
  });

  // Mutations
  const submitEssayMut = useMutation({
    mutationFn: essayService.submitRegistration,
    onSuccess: () => {
      toast.success("Gửi hồ sơ Tiểu luận thành công");
      qc.invalidateQueries({ queryKey: ["essay", "registrations"] });
      closeModals();
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const resubmitEssayMut = useMutation({
    mutationFn: ({ id, body }) => essayService.resubmitRegistration(id, body),
    onSuccess: () => {
      toast.success("Đã gửi lại hồ sơ Tiểu luận");
      qc.invalidateQueries({ queryKey: ["essay", "registrations"] });
      closeModals();
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const submitProjectMut = useMutation({
    mutationFn: projectService.submitRegistration,
    onSuccess: () => {
      toast.success("Gửi đề xuất Đồ án thành công");
      qc.invalidateQueries({ queryKey: ["project", "registrations"] });
      closeModals();
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const resubmitProjectMut = useMutation({
    mutationFn: ({ id, body }) => projectService.resubmitRegistration(id, body),
    onSuccess: () => {
      toast.success("Đã gửi lại hồ sơ Đồ án");
      qc.invalidateQueries({ queryKey: ["project", "registrations"] });
      closeModals();
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const closeModals = () => {
    setCreateOpen(false);
    setResubmitTarget(null);
    setDetailTarget(null);
    setScopeId("");
    setLecturerId("");
    setTopicTitle("");
    setDescription("");
    setFormError("");
  };

  const openCreateModal = () => {
    setFormError("");
    setTopicTitle("");
    setDescription("");
    if (tab === "ESSAY") {
      const firstOpen = sectionsQ.data?.find((s) => s.is_registration_open) ?? sectionsQ.data?.[0];
      setScopeId(firstOpen ? String(firstOpen.id) : "");
    } else {
      const firstOpen = periodsQ.data?.find((p) => p.is_registration_open) ?? periodsQ.data?.[0];
      setScopeId(firstOpen ? String(firstOpen.id) : "");
      setLecturerId(lecturersQ.data?.[0] ? String(lecturersQ.data[0].id) : "");
    }
    setCreateOpen(true);
  };

  const openResubmitModal = (type, row) => {
    setDetailTarget(null);
    setFormError("");
    setTopicTitle(row.topic_title || "");
    setDescription(row.description || "");
    setLecturerId(row.proposed_lecturer?.id ? String(row.proposed_lecturer.id) : "");
    setResubmitTarget({ type, row });
  };

  const openDetailsModal = (type, row) => setDetailTarget({ type, row });

  const handleCreateSubmit = (e) => {
    e.preventDefault();
    if (!scopeId || !topicTitle.trim() || !description.trim()) {
      setFormError("Vui lòng nhập đầy đủ thông tin bắt buộc.");
      return;
    }
    if (tab === "ESSAY") {
      submitEssayMut.mutate({
        section_id: Number(scopeId),
        topic_title: topicTitle.trim(),
        description: description.trim(),
      });
    } else {
      if (!lecturerId) {
        setFormError("Vui lòng chọn giảng viên hướng dẫn đề xuất.");
        return;
      }
      submitProjectMut.mutate({
        period_id: Number(scopeId),
        proposed_lecturer_id: Number(lecturerId),
        topic_title: topicTitle.trim(),
        description: description.trim(),
      });
    }
  };

  const handleResubmit = (e) => {
    e.preventDefault();
    if (!topicTitle.trim() || !description.trim()) {
      setFormError("Vui lòng nhập tên đề tài và mô tả.");
      return;
    }
    if (resubmitTarget.type === "ESSAY") {
      resubmitEssayMut.mutate({
        id: resubmitTarget.row.id,
        body: { topic_title: topicTitle.trim(), description: description.trim() },
      });
    } else {
      resubmitProjectMut.mutate({
        id: resubmitTarget.row.id,
        body: {
          topic_title: topicTitle.trim(),
          description: description.trim(),
          proposed_lecturer_id: lecturerId ? Number(lecturerId) : null,
        },
      });
    }
  };

  const isEssay = tab === "ESSAY";
  const activeQ = isEssay ? essayRegsQ : projectRegsQ;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Đăng ký đề tài"
        description="Gửi đề xuất đề tài Tiểu luận theo lớp học phần hoặc Đồ án tốt nghiệp theo đợt"
        actions={
          <Button icon={Plus} onClick={openCreateModal}>
            {isEssay ? "Đăng ký Tiểu luận" : "Đăng ký Đồ án"}
          </Button>
        }
      />

      {/* Tabs chuyển luồng */}
      <div className="flex gap-2 border-b border-border pb-4">
        <Button
          variant={isEssay ? "primary" : "secondary"}
          size="sm"
          onClick={() => setTab("ESSAY")}
        >
          Tiểu luận ({essayRegsQ.data?.length ?? 0})
        </Button>
        <Button
          variant={!isEssay ? "primary" : "secondary"}
          size="sm"
          onClick={() => setTab("PROJECT")}
        >
          Đồ án tốt nghiệp ({projectRegsQ.data?.length ?? 0})
        </Button>
      </div>

      {/* Thẻ thông tin lớp / đợt đang mở */}
      {isEssay && sectionsQ.data && sectionsQ.data.length > 0 && (
        <Card title="Lớp học phần của bạn">
          <div className="grid gap-4 md:grid-cols-2">
            {sectionsQ.data.map((sec) => (
              <div
                key={sec.id}
                className="flex flex-col gap-2 rounded-lg border border-border bg-bg p-4 text-sm"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-fg">
                    {sec.section_code} — {sec.course_name}
                  </span>
                  <Badge tone={sec.is_registration_open ? "success" : "danger"}>
                    {sec.is_registration_open ? "Đang mở ĐK" : "Hết hạn ĐK"}
                  </Badge>
                </div>
                <p className="text-xs text-muted">
                  GV phụ trách: {sec.lecturer_name} • Nhóm {sec.min_members}–{sec.max_members} SV •
                  Chấm: {sec.grading_mode === "SHARED" ? "Chung nhóm" : "Riêng từng SV"}
                </p>
                <p className="text-xs text-muted">
                  Hạn ĐK: {formatDateTime(sec.registration_deadline)} • Hạn nộp:{" "}
                  {formatDateTime(sec.submission_deadline)}
                </p>
              </div>
            ))}
          </div>
        </Card>
      )}

      {!isEssay && periodsQ.data && periodsQ.data.length > 0 && (
        <Card title="Đợt Đồ án tốt nghiệp">
          <div className="grid gap-4 md:grid-cols-2">
            {periodsQ.data.map((p) => (
              <div
                key={p.id}
                className="flex flex-col gap-2 rounded-lg border border-border bg-bg p-4 text-sm"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-fg">
                    {p.period_code} — {p.period_name}
                  </span>
                  <Badge tone={p.is_registration_open ? "success" : "danger"}>
                    {p.is_registration_open ? "Đang mở ĐK" : "Đã đóng"}
                  </Badge>
                </div>
                <p className="text-xs text-muted">
                  HK{p.semester} ({p.academic_year}) • Mở từ {formatDateTime(p.registration_start_at)}{" "}
                  đến {formatDateTime(p.registration_deadline)}
                </p>
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* Bảng hồ sơ */}
      {activeQ.isLoading && <Spinner />}
      {activeQ.isError && (
        <ErrorState message={getErrorMessage(activeQ.error)} onRetry={activeQ.refetch} />
      )}
      {activeQ.data?.length === 0 && (
        <EmptyState
          icon={FileText}
          title={isEssay ? "Chưa có hồ sơ Tiểu luận nào" : "Chưa có hồ sơ Đồ án nào"}
          description="Nhấn nút ở góc trên bên phải để gửi đề xuất đề tài mới."
          action={<Button onClick={openCreateModal}>Gửi đề tài ngay</Button>}
        />
      )}
      {activeQ.data?.length > 0 && (
        <Card title={isEssay ? "Danh sách hồ sơ Tiểu luận trong lớp" : "Hồ sơ Đồ án của tôi"}>
          <DataTable
            rowKey="id"
            rows={activeQ.data}
            columns={
              isEssay
                ? [
                    {
                      key: "topic_title",
                      header: "Đề tài",
                      render: (r) => (
                        <p className="font-medium text-fg">{r.topic_title}</p>
                      ),
                    },
                    {
                      key: "group_name",
                      header: "Nhóm",
                      render: (r) => r.group_name ?? "Cá nhân",
                    },
                    {
                      key: "submitter",
                      header: "Trưởng nhóm / SV",
                      render: (r) =>
                        r.submitter ? (
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="text-fg">
                              {r.submitter.student_code} — {r.submitter.full_name}
                            </span>
                            {r.group_name && <Badge tone="info">Trưởng nhóm</Badge>}
                          </div>
                        ) : (
                          "—"
                        ),
                    },
                    {
                      key: "status",
                      header: "Trạng thái",
                      render: (r) => <StatusBadge status={r.status} />,
                    },
                    {
                      key: "actions",
                      header: "",
                      className: "text-right",
                      render: (r) => (
                        <Button
                          size="sm"
                          variant="secondary"
                          icon={Eye}
                          onClick={() => openDetailsModal("ESSAY", r)}
                        >
                          Xem chi tiết
                        </Button>
                      ),
                    },
                  ]
                : [
                    {
                      key: "topic_title",
                      header: "Đề tài Đồ án",
                      render: (r) => (
                        <p className="font-medium text-fg">{r.topic_title}</p>
                      ),
                    },
                    {
                      key: "period_code",
                      header: "Đợt",
                      render: (r) => r.period_code,
                    },
                    {
                      key: "status",
                      header: "Trạng thái",
                      render: (r) => <StatusBadge status={r.status} />,
                    },
                    {
                      key: "actions",
                      header: "",
                      className: "text-right",
                      render: (r) => (
                        <Button
                          size="sm"
                          variant="secondary"
                          icon={Eye}
                          onClick={() => openDetailsModal("PROJECT", r)}
                        >
                          Xem chi tiết
                        </Button>
                      ),
                    },
                  ]
            }
          />
        </Card>
      )}

      {/* Modal gửi mới */}
      <Modal
        open={createOpen}
        onClose={closeModals}
        title={isEssay ? "Đăng ký đề tài Tiểu luận" : "Đăng ký đề tài Đồ án tốt nghiệp"}
        footer={
          <>
            <Button variant="secondary" onClick={closeModals}>
              Hủy
            </Button>
            <Button
              loading={submitEssayMut.isPending || submitProjectMut.isPending}
              onClick={handleCreateSubmit}
            >
              Gửi hồ sơ
            </Button>
          </>
        }
      >
        <form onSubmit={handleCreateSubmit} className="space-y-4">
          {isEssay ? (
            <Select
              label="Lớp học phần"
              value={scopeId}
              onChange={(e) => setScopeId(e.target.value)}
              placeholder="-- Chọn lớp học phần --"
              options={(sectionsQ.data ?? []).map((s) => ({
                value: String(s.id),
                label: `${s.section_code} — ${s.course_name}${s.is_registration_open ? "" : " (Đã đóng)"}`,
              }))}
            />
          ) : (
            <>
              <Select
                label="Đợt Đồ án"
                value={scopeId}
                onChange={(e) => setScopeId(e.target.value)}
                placeholder="-- Chọn đợt Đồ án --"
                options={(periodsQ.data ?? []).map((p) => ({
                  value: String(p.id),
                  label: `${p.period_code} — ${p.period_name}`,
                }))}
              />
              <Select
                label="Giảng viên hướng dẫn đề xuất"
                value={lecturerId}
                onChange={(e) => setLecturerId(e.target.value)}
                placeholder="-- Chọn giảng viên --"
                options={(lecturersQ.data ?? []).map((l) => ({
                  value: String(l.id),
                  label: `${l.lecturer_code} — ${l.full_name}`,
                }))}
              />
            </>
          )}
          <Input
            label="Tên đề tài"
            value={topicTitle}
            onChange={(e) => setTopicTitle(e.target.value)}
            placeHolder="Nhập tên đề tài đề xuất"
          />
          <Textarea
            label="Mô tả ngắn gọn"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeHolder="Mục tiêu, phạm vi và công nghệ dự kiến"
          />
          {formError && <p className="text-xs text-danger">{formError}</p>}
        </form>
      </Modal>

      {/* Modal sửa & gửi lại */}
      <Modal
        open={!!resubmitTarget}
        onClose={closeModals}
        title="Sửa và gửi lại hồ sơ bị từ chối"
        footer={
          <>
            <Button variant="secondary" onClick={closeModals}>
              Hủy
            </Button>
            <Button
              loading={resubmitEssayMut.isPending || resubmitProjectMut.isPending}
              onClick={handleResubmit}
            >
              Gửi lại
            </Button>
          </>
        }
      >
        <form onSubmit={handleResubmit} className="space-y-4">
          {resubmitTarget?.row?.rejection_reason && (
            <div className="rounded-lg border border-danger/30 bg-danger/10 p-3 text-xs text-danger">
              Lý do từ chối trước đó: {resubmitTarget.row.rejection_reason}
            </div>
          )}
          {resubmitTarget?.type === "PROJECT" && (
            <Select
              label="Giảng viên hướng dẫn đề xuất (có thể đổi)"
              required={false}
              value={lecturerId}
              onChange={(e) => setLecturerId(e.target.value)}
              options={(lecturersQ.data ?? []).map((l) => ({
                value: String(l.id),
                label: `${l.lecturer_code} — ${l.full_name}`,
              }))}
            />
          )}
          <Input
            label="Tên đề tài"
            value={topicTitle}
            onChange={(e) => setTopicTitle(e.target.value)}
            placeHolder="Nhập tên đề tài mới"
          />
          <Textarea
            label="Mô tả"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeHolder="Cập nhật mô tả theo góp ý của giảng viên"
          />
          {formError && <p className="text-xs text-danger">{formError}</p>}
        </form>
      </Modal>

      <Modal
        open={!!detailTarget}
        onClose={closeModals}
        title={`Chi tiết hồ sơ ${detailTarget?.type === "ESSAY" ? "Tiểu luận" : "Đồ án"}`}
        size="lg"
        footer={
          <>
            {detailTarget?.row?.can_resubmit && (
              <Button
                icon={RotateCcw}
                onClick={() => openResubmitModal(detailTarget.type, detailTarget.row)}
              >
                Sửa & gửi lại
              </Button>
            )}
            <Button variant="secondary" onClick={closeModals}>
              Đóng
            </Button>
          </>
        }
      >
        {detailTarget && (
          <div className="space-y-4">
            <dl className="grid gap-4 sm:grid-cols-2">
              <div className="sm:col-span-2">
                <dt className="text-xs text-muted">Tên đề tài</dt>
                <dd className="mt-1 font-medium text-fg">{detailTarget.row.topic_title}</dd>
              </div>
              <div>
                <dt className="text-xs text-muted">
                  {detailTarget.type === "ESSAY" ? "Nhóm" : "Đợt"}
                </dt>
                <dd className="mt-1 text-fg">
                  {detailTarget.type === "ESSAY"
                    ? detailTarget.row.group_name ?? "Cá nhân"
                    : `${detailTarget.row.period_code} — ${detailTarget.row.period_name}`}
                </dd>
              </div>
              {detailTarget.type === "ESSAY" ? (
                <div>
                  <dt className="text-xs text-muted">Lớp học phần</dt>
                  <dd className="mt-1 text-fg">
                    {sectionsQ.data?.find((s) => s.id === detailTarget.row.section_id)?.section_code ??
                      "—"}
                  </dd>
                </div>
              ) : (
                <div>
                  <dt className="text-xs text-muted">Giảng viên đề xuất</dt>
                  <dd className="mt-1 text-fg">
                    {detailTarget.row.proposed_lecturer
                      ? `${detailTarget.row.proposed_lecturer.lecturer_code} — ${detailTarget.row.proposed_lecturer.full_name}`
                      : "—"}
                  </dd>
                </div>
              )}
              <div>
                <dt className="text-xs text-muted">Người gửi</dt>
                <dd className="mt-1 text-fg">
                  {detailTarget.row.submitter.student_code} — {detailTarget.row.submitter.full_name}
                </dd>
              </div>
              <div>
                <dt className="text-xs text-muted">Trạng thái</dt>
                <dd className="mt-1">
                  <StatusBadge status={detailTarget.row.status} />
                </dd>
              </div>
              <div>
                <dt className="text-xs text-muted">Gửi lúc</dt>
                <dd className="mt-1 text-fg">{formatDateTime(detailTarget.row.submitted_at)}</dd>
              </div>
            </dl>
            <div>
              <p className="text-xs text-muted">Mô tả</p>
              <p className="mt-1 whitespace-pre-wrap text-fg">{detailTarget.row.description}</p>
            </div>
            {detailTarget.row.rejection_reason && (
              <div className="rounded-lg border border-danger/30 bg-danger/10 p-3">
                <p className="text-xs font-medium text-danger">Lý do từ chối</p>
                <p className="mt-1 whitespace-pre-wrap text-sm text-danger">
                  {detailTarget.row.rejection_reason}
                </p>
              </div>
            )}
          </div>
        )}
      </Modal>
    </div>
  );
}

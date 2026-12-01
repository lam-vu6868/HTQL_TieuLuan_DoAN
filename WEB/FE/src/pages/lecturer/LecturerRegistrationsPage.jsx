/** Trang Duyệt đề tài của Giảng viên: gồm 2 tab Tiểu luận và Đồ án, duyệt hoặc từ chối kèm lý do. */
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, ClipboardCheck, Eye, X } from "lucide-react";
import { toast } from "sonner";

import Button from "@/components/ui/Button";
import Card from "@/components/ui/Card";
import ConfirmDialog from "@/components/ui/ConfirmDialog";
import DataTable from "@/components/ui/DataTable";
import EmptyState from "@/components/ui/EmptyState";
import ErrorState from "@/components/ui/ErrorState";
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

export default function LecturerRegistrationsPage() {
  const qc = useQueryClient();
  const [tab, setTab] = useState("ESSAY"); // ESSAY | PROJECT
  const [statusFilter, setStatusFilter] = useState("");
  const [approveTarget, setApproveTarget] = useState(null);
  const [rejectTarget, setRejectTarget] = useState(null);
  const [detailTarget, setDetailTarget] = useState(null); // { type, row }
  const [rejectReason, setRejectReason] = useState("");
  const [reasonError, setReasonError] = useState("");

  const params = statusFilter ? { status: statusFilter } : {};

  const essayRegsQ = useQuery({
    queryKey: ["essay", "registrations", "lecturer", statusFilter],
    queryFn: () => essayService.listRegistrations(params),
  });

  const projectRegsQ = useQuery({
    queryKey: ["project", "registrations", "lecturer", statusFilter],
    queryFn: () => projectService.listRegistrations(params),
  });

  const sectionsQ = useQuery({
    queryKey: ["essay", "sections"],
    queryFn: essayService.listSections,
    enabled: tab === "ESSAY",
  });

  const reviewEssayMut = useMutation({
    mutationFn: ({ id, body }) => essayService.reviewRegistration(id, body),
    onSuccess: (_, vars) => {
      toast.success(vars.body.decision === "APPROVED" ? "Đã duyệt hồ sơ Tiểu luận" : "Đã từ chối hồ sơ Tiểu luận");
      qc.invalidateQueries({ queryKey: ["essay", "registrations"] });
      closeModals();
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const reviewProjectMut = useMutation({
    mutationFn: ({ id, body }) => projectService.reviewRegistration(id, body),
    onSuccess: (_, vars) => {
      toast.success(
        vars.body.decision === "APPROVED"
          ? "Đã duyệt Đồ án và tạo phân công GVHD"
          : "Đã từ chối hồ sơ Đồ án",
      );
      qc.invalidateQueries({ queryKey: ["project", "registrations"] });
      qc.invalidateQueries({ queryKey: ["project", "assignments"] });
      closeModals();
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const closeModals = () => {
    setApproveTarget(null);
    setRejectTarget(null);
    setDetailTarget(null);
    setRejectReason("");
    setReasonError("");
  };

  const isEssay = tab === "ESSAY";
  const activeQ = isEssay ? essayRegsQ : projectRegsQ;
  const activeMut = isEssay ? reviewEssayMut : reviewProjectMut;

  const handleConfirmApprove = () => {
    if (!approveTarget) return;
    activeMut.mutate({ id: approveTarget.id, body: { decision: "APPROVED" } });
  };

  const handleConfirmReject = (e) => {
    e.preventDefault();
    if (!rejectReason.trim()) {
      setReasonError("Vui lòng nhập lý do từ chối.");
      return;
    }
    activeMut.mutate({
      id: rejectTarget.id,
      body: { decision: "REJECTED", reason: rejectReason.trim() },
    });
  };

  const openDetailsModal = (row) => setDetailTarget({ type: tab, row });

  const openApproveDialog = (row) => {
    setDetailTarget(null);
    setApproveTarget(row);
  };

  const openRejectDialog = (row) => {
    setDetailTarget(null);
    setRejectReason("");
    setReasonError("");
    setRejectTarget(row);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Duyệt đề tài"
        description="Xét duyệt hoặc từ chối hồ sơ Tiểu luận thuộc lớp phụ trách và đề xuất Đồ án gửi tới bạn"
      />

      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-border pb-4">
        <div className="flex gap-2">
          <Button
            size="sm"
            variant={isEssay ? "primary" : "secondary"}
            onClick={() => setTab("ESSAY")}
          >
            Tiểu luận ({essayRegsQ.data?.length ?? 0})
          </Button>
          <Button
            size="sm"
            variant={!isEssay ? "primary" : "secondary"}
            onClick={() => setTab("PROJECT")}
          >
            Đồ án tốt nghiệp ({projectRegsQ.data?.length ?? 0})
          </Button>
        </div>

        <div className="w-56">
          <Select
            required={false}
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            options={[
              { value: "", label: "Tất cả trạng thái" },
              { value: "PENDING", label: "Chờ duyệt" },
              { value: "APPROVED", label: "Đã duyệt" },
              { value: "REJECTED", label: "Bị từ chối" },
            ]}
          />
        </div>
      </div>

      {activeQ.isLoading && <Spinner />}
      {activeQ.isError && (
        <ErrorState message={getErrorMessage(activeQ.error)} onRetry={activeQ.refetch} />
      )}
      {activeQ.data?.length === 0 && (
        <EmptyState
          icon={ClipboardCheck}
          title="Không có hồ sơ nào"
          description="Thử đổi bộ lọc trạng thái hoặc chuyển sang tab khác."
        />
      )}

      {activeQ.data?.length > 0 && (
        <Card title={isEssay ? "Hồ sơ Tiểu luận" : "Đề xuất Đồ án tốt nghiệp"}>
          <DataTable
            rowKey="id"
            rows={activeQ.data}
            columns={[
              {
                key: "topic_title",
                header: "Đề tài",
                render: (r) => (
                  <p className="font-medium text-fg">{r.topic_title}</p>
                ),
              },
              {
                key: "submitter",
                header: "Sinh viên gửi",
                render: (r) => `${r.submitter.student_code} — ${r.submitter.full_name}`,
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
                    onClick={() => openDetailsModal(r)}
                  >
                    Xem chi tiết
                  </Button>
                ),
              },
            ]}
          />
        </Card>
      )}

      <ConfirmDialog
        open={!!approveTarget}
        onClose={closeModals}
        title="Xác nhận duyệt đề tài"
        message={
          isEssay
            ? `Duyệt đề tài Tiểu luận "${approveTarget?.topic_title}"?`
            : `Duyệt đề tài Đồ án "${approveTarget?.topic_title}" và nhận làm GVHD cho sinh viên ${approveTarget?.submitter?.full_name}?`
        }
        confirmText="Xác nhận duyệt"
        loading={activeMut.isPending}
        onConfirm={handleConfirmApprove}
      />

      <Modal
        open={!!rejectTarget}
        onClose={closeModals}
        title="Từ chối hồ sơ đề tài"
        size="sm"
        footer={
          <>
            <Button variant="secondary" onClick={closeModals}>
              Hủy
            </Button>
            <Button
              variant="danger"
              loading={activeMut.isPending}
              onClick={handleConfirmReject}
            >
              Xác nhận từ chối
            </Button>
          </>
        }
      >
        <form onSubmit={handleConfirmReject} className="space-y-4">
          <p className="text-sm text-muted">
            Đề tài: <span className="font-medium text-fg">{rejectTarget?.topic_title}</span>
          </p>
          <Textarea
            label="Lý do từ chối"
            placeHolder="Nhập góp ý để sinh viên chỉnh sửa và gửi lại"
            value={rejectReason}
            onChange={(e) => {
              setRejectReason(e.target.value);
              setReasonError("");
            }}
            error={reasonError}
          />
        </form>
      </Modal>

      <Modal
        open={!!detailTarget}
        onClose={closeModals}
        title={`Chi tiết hồ sơ ${detailTarget?.type === "ESSAY" ? "Tiểu luận" : "Đồ án"}`}
        size="lg"
        footer={
          <>
            <Button variant="secondary" onClick={closeModals}>
              Đóng
            </Button>
            {detailTarget?.row?.status === "PENDING" && (
              <>
                <Button
                  variant="danger"
                  icon={X}
                  onClick={() => openRejectDialog(detailTarget.row)}
                >
                  Từ chối
                </Button>
                <Button icon={Check} onClick={() => openApproveDialog(detailTarget.row)}>
                  Duyệt
                </Button>
              </>
            )}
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
                  {detailTarget.type === "ESSAY" ? "Lớp học phần" : "Đợt"}
                </dt>
                <dd className="mt-1 text-fg">
                  {detailTarget.type === "ESSAY"
                    ? sectionsQ.data?.find((s) => s.id === detailTarget.row.section_id)
                        ?.section_code ?? "—"
                    : `${detailTarget.row.period_code} — ${detailTarget.row.period_name}`}
                </dd>
              </div>
              <div>
                <dt className="text-xs text-muted">
                  {detailTarget.type === "ESSAY" ? "Nhóm" : "Giảng viên đề xuất"}
                </dt>
                <dd className="mt-1 text-fg">
                  {detailTarget.type === "ESSAY"
                    ? detailTarget.row.group_name ?? "Cá nhân"
                    : detailTarget.row.proposed_lecturer
                      ? `${detailTarget.row.proposed_lecturer.lecturer_code} — ${detailTarget.row.proposed_lecturer.full_name}`
                      : "—"}
                </dd>
              </div>
              <div>
                <dt className="text-xs text-muted">Sinh viên gửi</dt>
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
              {detailTarget.row.reviewed_at && (
                <div>
                  <dt className="text-xs text-muted">Duyệt lúc</dt>
                  <dd className="mt-1 text-fg">{formatDateTime(detailTarget.row.reviewed_at)}</dd>
                </div>
              )}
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

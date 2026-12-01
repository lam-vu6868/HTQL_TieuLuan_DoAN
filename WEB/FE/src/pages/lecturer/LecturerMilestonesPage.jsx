/** Trang Quản lý Mốc thời gian Đồ án (M5) của Giảng viên hướng dẫn: xem, tạo, sửa, xóa mốc nộp. */
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CalendarClock, Pencil, Plus, Trash2 } from "lucide-react";
import { toast } from "sonner";

import Badge from "@/components/ui/Badge";
import Button from "@/components/ui/Button";
import Card from "@/components/ui/Card";
import ConfirmDialog from "@/components/ui/ConfirmDialog";
import DataTable from "@/components/ui/DataTable";
import EmptyState from "@/components/ui/EmptyState";
import ErrorState from "@/components/ui/ErrorState";
import Input from "@/components/ui/Input";
import Modal from "@/components/ui/Modal";
import PageHeader from "@/components/ui/PageHeader";
import Select from "@/components/ui/Select";
import Spinner from "@/components/ui/Spinner";
import { milestoneService } from "@/services/milestoneService";
import { projectService } from "@/services/projectService";
import { getErrorMessage } from "@/utils/error";
import { formatDateTime } from "@/utils/format";

function toDatetimeLocalValue(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

export default function LecturerMilestonesPage() {
  const qc = useQueryClient();
  const [selectedAssignmentId, setSelectedAssignmentId] = useState("");
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [deleteTarget, setDeleteTarget] = useState(null);

  // Form state
  const [milestoneName, setMilestoneName] = useState("");
  const [sequenceNo, setSequenceNo] = useState("1");
  const [deadline, setDeadline] = useState("");
  const [isFinal, setIsFinal] = useState(false);

  const assignmentsQ = useQuery({
    queryKey: ["project", "assignments", "lecturer"],
    queryFn: () => projectService.listAssignments(),
  });

  const activeAssignmentId =
    selectedAssignmentId || (assignmentsQ.data?.[0] ? String(assignmentsQ.data[0].id) : "");

  const milestonesQ = useQuery({
    queryKey: ["milestones", activeAssignmentId],
    queryFn: () => milestoneService.list(Number(activeAssignmentId)),
    enabled: !!activeAssignmentId,
  });

  const createMut = useMutation({
    mutationFn: milestoneService.create,
    onSuccess: () => {
      toast.success("Tạo mốc nộp thành công");
      qc.invalidateQueries({ queryKey: ["milestones"] });
      closeModal();
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const updateMut = useMutation({
    mutationFn: ({ id, body }) => milestoneService.update(id, body),
    onSuccess: () => {
      toast.success("Cập nhật mốc nộp thành công");
      qc.invalidateQueries({ queryKey: ["milestones"] });
      closeModal();
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const deleteMut = useMutation({
    mutationFn: milestoneService.remove,
    onSuccess: () => {
      toast.success("Đã xóa mốc nộp");
      qc.invalidateQueries({ queryKey: ["milestones"] });
      setDeleteTarget(null);
    },
    onError: (err) => {
      toast.error(getErrorMessage(err));
      setDeleteTarget(null);
    },
  });

  const closeModal = () => {
    setModalOpen(false);
    setEditing(null);
    setMilestoneName("");
    setSequenceNo("1");
    setDeadline("");
    setIsFinal(false);
  };

  const openCreate = () => {
    const nextSeq = (milestonesQ.data?.reduce((m, x) => Math.max(m, x.sequence_no), 0) ?? 0) + 1;
    setEditing(null);
    setMilestoneName("");
    setSequenceNo(String(nextSeq));
    setDeadline("");
    setIsFinal(false);
    setModalOpen(true);
  };

  const openEdit = (row) => {
    setEditing(row);
    setMilestoneName(row.milestone_name);
    setSequenceNo(String(row.sequence_no));
    setDeadline(toDatetimeLocalValue(row.deadline));
    setIsFinal(row.is_final);
    setModalOpen(true);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!milestoneName.trim() || !sequenceNo || !deadline) {
      toast.error("Vui lòng nhập đầy đủ tên mốc, thứ tự và hạn nộp");
      return;
    }
    const isoDeadline = new Date(deadline).toISOString();
    if (editing) {
      updateMut.mutate({
        id: editing.id,
        body: {
          milestone_name: milestoneName.trim(),
          sequence_no: Number(sequenceNo),
          deadline: isoDeadline,
          is_final: isFinal,
        },
      });
    } else {
      createMut.mutate({
        assignment_id: Number(activeAssignmentId),
        milestone_name: milestoneName.trim(),
        sequence_no: Number(sequenceNo),
        deadline: isoDeadline,
        is_final: isFinal,
      });
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Mốc thời gian Đồ án"
        description="Thiết lập và theo dõi các mốc nộp báo cáo định kỳ cho sinh viên bạn hướng dẫn"
        actions={
          activeAssignmentId ? (
            <Button icon={Plus} onClick={openCreate}>
              Thêm mốc nộp
            </Button>
          ) : null
        }
      />

      {assignmentsQ.isLoading && <Spinner />}
      {assignmentsQ.isError && (
        <ErrorState message={getErrorMessage(assignmentsQ.error)} onRetry={assignmentsQ.refetch} />
      )}
      {assignmentsQ.data?.length === 0 && (
        <EmptyState
          icon={CalendarClock}
          title="Bạn chưa hướng dẫn sinh viên Đồ án nào"
          description="Sau khi bạn duyệt đề xuất Đồ án của sinh viên, phân công GVHD sẽ xuất hiện tại đây."
        />
      )}

      {assignmentsQ.data?.length > 0 && (
        <Card>
          <Select
            label="Chọn sinh viên / Đồ án đang hướng dẫn"
            required={false}
            value={activeAssignmentId}
            onChange={(e) => setSelectedAssignmentId(e.target.value)}
            options={assignmentsQ.data.map((a) => ({
              value: String(a.id),
              label: `${a.student_code} — ${a.student_name} (${a.topic_title ?? a.period_code})`,
            }))}
          />
        </Card>
      )}

      {activeAssignmentId && (
        <Card title="Danh sách mốc nộp">
          {milestonesQ.isLoading && <Spinner />}
          {milestonesQ.isError && (
            <ErrorState message={getErrorMessage(milestonesQ.error)} onRetry={milestonesQ.refetch} />
          )}
          {milestonesQ.data && (
            <DataTable
              rowKey="id"
              rows={milestonesQ.data}
              emptyText="Chưa có mốc nộp nào cho sinh viên này"
              columns={[
                { key: "sequence_no", header: "Thứ tự" },
                {
                  key: "milestone_name",
                  header: "Tên mốc",
                  render: (r) => (
                    <div className="flex items-center gap-2">
                      <span className="font-medium text-fg">{r.milestone_name}</span>
                      {r.is_final && <Badge tone="info">Mốc cuối</Badge>}
                    </div>
                  ),
                },
                {
                  key: "deadline",
                  header: "Hạn nộp",
                  render: (r) => formatDateTime(r.deadline),
                },
                {
                  key: "status",
                  header: "Trạng thái nộp",
                  render: (r) =>
                    r.has_submission ? (
                      <Badge tone={r.is_late ? "danger" : "success"}>
                        {r.is_late ? "Đã nộp (Trễ)" : "Đã nộp đúng hạn"}
                      </Badge>
                    ) : r.is_overdue ? (
                      <Badge tone="danger">Quá hạn</Badge>
                    ) : (
                      <Badge tone="warning">Chưa nộp</Badge>
                    ),
                },
                {
                  key: "actions",
                  header: "",
                  className: "text-right",
                  render: (r) => (
                    <div className="inline-flex gap-2">
                      <Button size="sm" variant="secondary" icon={Pencil} onClick={() => openEdit(r)}>
                        Sửa
                      </Button>
                      <Button
                        size="sm"
                        variant="danger"
                        icon={Trash2}
                        disabled={r.has_submission}
                        onClick={() => setDeleteTarget(r)}
                      >
                        Xóa
                      </Button>
                    </div>
                  ),
                },
              ]}
            />
          )}
        </Card>
      )}

      <Modal
        open={modalOpen}
        onClose={closeModal}
        title={editing ? "Cập nhật mốc nộp" : "Tạo mốc nộp mới"}
        size="sm"
        footer={
          <>
            <Button variant="secondary" onClick={closeModal}>
              Hủy
            </Button>
            <Button loading={createMut.isPending || updateMut.isPending} onClick={handleSubmit}>
              {editing ? "Lưu thay đổi" : "Tạo mốc"}
            </Button>
          </>
        }
      >
        <form onSubmit={handleSubmit} className="space-y-4">
          <Input
            label="Tên mốc"
            placeHolder="Ví dụ: Nộp báo cáo giữa kỳ"
            value={milestoneName}
            onChange={(e) => setMilestoneName(e.target.value)}
          />
          <Input
            label="Thứ tự mốc"
            inputType="number"
            value={sequenceNo}
            onChange={(e) => setSequenceNo(e.target.value)}
          />
          <Input
            label="Hạn nộp"
            inputType="datetime-local"
            value={deadline}
            onChange={(e) => setDeadline(e.target.value)}
          />
          <label className="flex items-center gap-2 text-sm text-fg">
            <input
              type="checkbox"
              checked={isFinal}
              onChange={(e) => setIsFinal(e.target.checked)}
              className="h-4 w-4 rounded border-border"
            />
            Đánh dấu là mốc cuối kỳ (dùng để chấm điểm)
          </label>
        </form>
      </Modal>

      <ConfirmDialog
        open={!!deleteTarget}
        onClose={() => setDeleteTarget(null)}
        title="Xác nhận xóa mốc nộp"
        message={`Bạn chắc chắn muốn xóa mốc "${deleteTarget?.milestone_name}"?`}
        confirmText="Xóa mốc"
        danger
        loading={deleteMut.isPending}
        onConfirm={() => deleteTarget && deleteMut.mutate(deleteTarget.id)}
      />
    </div>
  );
}

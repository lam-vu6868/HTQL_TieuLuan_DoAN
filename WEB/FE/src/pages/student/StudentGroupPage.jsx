/** Trang Nhóm Tiểu luận của Sinh viên: xem nhóm hiện tại, tạo nhóm và thêm thành viên bằng mã SV. */
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Crown, UserPlus, Users } from "lucide-react";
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
import { essayService } from "@/services/essayService";
import { getErrorMessage } from "@/utils/error";

export default function StudentGroupPage() {
  const qc = useQueryClient();
  const [selectedSectionId, setSelectedSectionId] = useState("");
  const [createOpen, setCreateOpen] = useState(false);
  const [groupName, setGroupName] = useState("");
  const [studentCode, setStudentCode] = useState("");

  const sectionsQ = useQuery({
    queryKey: ["essay", "sections"],
    queryFn: essayService.listSections,
  });

  const activeSectionId =
    selectedSectionId || (sectionsQ.data?.[0] ? String(sectionsQ.data[0].id) : "");

  const groupQ = useQuery({
    queryKey: ["essay", "group", activeSectionId],
    queryFn: () => essayService.getMyGroup(Number(activeSectionId)),
    enabled: !!activeSectionId,
  });

  const createGroupMut = useMutation({
    mutationFn: essayService.createGroup,
    onSuccess: () => {
      toast.success("Tạo nhóm thành công");
      qc.invalidateQueries({ queryKey: ["essay", "group"] });
      setCreateOpen(false);
      setGroupName("");
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const addMemberMut = useMutation({
    mutationFn: ({ groupId, code }) => essayService.addMember(groupId, code),
    onSuccess: () => {
      toast.success("Đã thêm thành viên vào nhóm");
      qc.invalidateQueries({ queryKey: ["essay", "group"] });
      setStudentCode("");
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const handleCreateGroup = (e) => {
    e.preventDefault();
    if (!groupName.trim() || !activeSectionId) return;
    createGroupMut.mutate({
      section_id: Number(activeSectionId),
      group_name: groupName.trim(),
    });
  };

  const handleAddMember = (e) => {
    e.preventDefault();
    if (!studentCode.trim() || !groupQ.data) return;
    addMemberMut.mutate({ groupId: groupQ.data.id, code: studentCode.trim() });
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Nhóm Tiểu luận của tôi"
        description="Tạo nhóm trong lớp học phần và thêm thành viên cùng lớp bằng mã sinh viên"
      />

      {sectionsQ.isLoading && <Spinner />}
      {sectionsQ.isError && (
        <ErrorState message={getErrorMessage(sectionsQ.error)} onRetry={sectionsQ.refetch} />
      )}

      {sectionsQ.data?.length === 0 && (
        <EmptyState icon={Users} title="Bạn chưa được xếp vào lớp học phần nào" />
      )}

      {sectionsQ.data?.length > 0 && (
        <Card>
          <Select
            label="Chọn lớp học phần"
            required={false}
            value={activeSectionId}
            onChange={(e) => setSelectedSectionId(e.target.value)}
            options={sectionsQ.data.map((s) => ({
              value: String(s.id),
              label: `${s.section_code} — ${s.course_name} (Tối đa ${s.max_members} SV/nhóm)`,
            }))}
          />
        </Card>
      )}

      {activeSectionId && groupQ.isLoading && <Spinner />}
      {activeSectionId && groupQ.isError && (
        <ErrorState message={getErrorMessage(groupQ.error)} onRetry={groupQ.refetch} />
      )}

      {activeSectionId && !groupQ.isLoading && !groupQ.isError && !groupQ.data && (
        <EmptyState
          icon={Users}
          title="Bạn chưa tham gia nhóm nào trong lớp này"
          description="Bạn có thể tự tạo nhóm mới (làm nhóm trưởng) hoặc chờ nhóm trưởng khác thêm bằng mã sinh viên."
          action={
            <Button icon={Users} onClick={() => setCreateOpen(true)}>
              Tạo nhóm mới
            </Button>
          }
        />
      )}

      {groupQ.data && (
        <Card
          title={`${groupQ.data.group_name} (${groupQ.data.members.length}/${groupQ.data.max_members} thành viên)`}
          actions={
            groupQ.data.registration_status ? (
              <StatusBadge status={groupQ.data.registration_status} />
            ) : (
              <Badge tone="neutral">Chưa gửi đề tài</Badge>
            )
          }
        >
          <div className="space-y-6">
            <DataTable
              rowKey="student_id"
              rows={groupQ.data.members}
              columns={[
                { key: "student_code", header: "Mã SV" },
                { key: "full_name", header: "Họ tên" },
                {
                  key: "is_leader",
                  header: "Vai trò",
                  render: (m) =>
                    m.is_leader ? (
                      <Badge tone="info">
                        <span className="inline-flex items-center gap-1">
                          <Crown className="h-3 w-3" /> Nhóm trưởng
                        </span>
                      </Badge>
                    ) : (
                      <Badge tone="neutral">Thành viên</Badge>
                    ),
                },
              ]}
            />

            {groupQ.data.can_edit_members ? (
              <form
                onSubmit={handleAddMember}
                className="flex flex-col gap-4 border-t border-border pt-4 sm:flex-row sm:items-end"
              >
                <Input
                  className="flex-1"
                  label="Thêm thành viên cùng lớp"
                  placeHolder="Nhập mã sinh viên (vd: SV006)"
                  value={studentCode}
                  onChange={(e) => setStudentCode(e.target.value)}
                />
                <Button
                  type="submit"
                  icon={UserPlus}
                  loading={addMemberMut.isPending}
                  disabled={groupQ.data.members.length >= groupQ.data.max_members}
                >
                  Thêm thành viên
                </Button>
              </form>
            ) : (
              <p className="text-xs text-muted">
                Danh sách thành viên đã khóa vì nhóm đang có hồ sơ chờ duyệt hoặc đã duyệt.
              </p>
            )}
          </div>
        </Card>
      )}

      <Modal
        open={createOpen}
        onClose={() => setCreateOpen(false)}
        title="Tạo nhóm Tiểu luận mới"
        size="sm"
        footer={
          <>
            <Button variant="secondary" onClick={() => setCreateOpen(false)}>
              Hủy
            </Button>
            <Button loading={createGroupMut.isPending} onClick={handleCreateGroup}>
              Tạo nhóm
            </Button>
          </>
        }
      >
        <form onSubmit={handleCreateGroup} className="space-y-4">
          <Input
            label="Tên nhóm"
            placeHolder="Ví dụ: Nhóm 2"
            value={groupName}
            onChange={(e) => setGroupName(e.target.value)}
          />
        </form>
      </Modal>
    </div>
  );
}

/** Trang Nộp bài của Sinh viên: xem các mốc/hạn nộp, upload/thay file, tải file & xem nhận xét GV. */
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Download, FileCheck2, Upload } from "lucide-react";
import { toast } from "sonner";

import Badge from "@/components/ui/Badge";
import Button from "@/components/ui/Button";
import Card from "@/components/ui/Card";
import ConfirmDialog from "@/components/ui/ConfirmDialog";
import EmptyState from "@/components/ui/EmptyState";
import ErrorState from "@/components/ui/ErrorState";
import FileInput from "@/components/ui/FileInput";
import PageHeader from "@/components/ui/PageHeader";
import Select from "@/components/ui/Select";
import Spinner from "@/components/ui/Spinner";
import { essayService } from "@/services/essayService";
import { projectService } from "@/services/projectService";
import { submissionService } from "@/services/submissionService";
import { getErrorMessage } from "@/utils/error";
import { formatDateTime } from "@/utils/format";

export default function StudentSubmissionsPage() {
  const qc = useQueryClient();
  const [selectedRegId, setSelectedRegId] = useState("");
  const [filesBySlot, setFilesBySlot] = useState({});
  const [confirmSlot, setConfirmSlot] = useState(null);

  // Lấy toàn bộ hồ sơ APPROVED của SV (cả Tiểu luận lẫn Đồ án)
  const essayRegsQ = useQuery({
    queryKey: ["essay", "registrations", "APPROVED"],
    queryFn: () => essayService.listRegistrations({ status: "APPROVED" }),
  });
  const projectRegsQ = useQuery({
    queryKey: ["project", "registrations", "APPROVED"],
    queryFn: () => projectService.listRegistrations({ status: "APPROVED" }),
  });

  const approvedRegs = [
    ...(essayRegsQ.data ?? []).map((r) => ({
      id: r.id,
      label: `[Tiểu luận] ${r.topic_title}${r.group_name ? ` (${r.group_name})` : ""}`,
    })),
    ...(projectRegsQ.data ?? []).map((r) => ({
      id: r.id,
      label: `[Đồ án] ${r.topic_title} (${r.period_code})`,
    })),
  ];

  const activeRegId = selectedRegId || (approvedRegs[0] ? String(approvedRegs[0].id) : "");

  const slotsQ = useQuery({
    queryKey: ["submissions", "slots", activeRegId],
    queryFn: () => submissionService.listSlots(Number(activeRegId)),
    enabled: !!activeRegId,
  });

  const uploadMut = useMutation({
    mutationFn: submissionService.submitFile,
    onSuccess: (sub) => {
      toast.success(sub.is_late ? "Nộp bài thành công (nộp trễ hạn)" : "Nộp bài thành công");
      qc.invalidateQueries({ queryKey: ["submissions", "slots", activeRegId] });
      setConfirmSlot(null);
      setFilesBySlot((prev) => ({ ...prev, [String(sub.milestone_id ?? "essay")]: null }));
    },
    onError: (err) => {
      toast.error(getErrorMessage(err));
      setConfirmSlot(null);
    },
  });

  const handleDownload = async (sub) => {
    try {
      await submissionService.downloadFile(sub.id, sub.original_filename);
    } catch (err) {
      toast.error(getErrorMessage(err, "Không thể tải file"));
    }
  };

  const isLoadingRegs = essayRegsQ.isLoading || projectRegsQ.isLoading;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Nộp báo cáo"
        description="Theo dõi hạn nộp, tải lên hoặc thay thế file báo cáo và xem nhận xét của giảng viên"
      />

      {isLoadingRegs && <Spinner />}
      {(essayRegsQ.isError || projectRegsQ.isError) && (
        <ErrorState
          message={getErrorMessage(essayRegsQ.error || projectRegsQ.error)}
          onRetry={() => {
            essayRegsQ.refetch();
            projectRegsQ.refetch();
          }}
        />
      )}

      {!isLoadingRegs && approvedRegs.length === 0 && (
        <EmptyState
          icon={FileCheck2}
          title="Chưa có hồ sơ nào được duyệt"
          description="Bạn chỉ có thể nộp báo cáo sau khi đề tài Tiểu luận hoặc Đồ án được giảng viên duyệt."
        />
      )}

      {approvedRegs.length > 0 && (
        <Card>
          <Select
            label="Chọn hồ sơ đã được duyệt"
            required={false}
            value={activeRegId}
            onChange={(e) => setSelectedRegId(e.target.value)}
            options={approvedRegs.map((r) => ({ value: String(r.id), label: r.label }))}
          />
        </Card>
      )}

      {activeRegId && slotsQ.isLoading && <Spinner />}
      {activeRegId && slotsQ.isError && (
        <ErrorState message={getErrorMessage(slotsQ.error)} onRetry={slotsQ.refetch} />
      )}
      {activeRegId && slotsQ.data?.length === 0 && (
        <EmptyState
          icon={Upload}
          title="Giảng viên chưa thiết lập mốc nộp"
          description="Vui lòng chờ giảng viên hướng dẫn tạo mốc nộp cho Đồ án của bạn."
        />
      )}

      {slotsQ.data?.length > 0 && (
        <div className="space-y-4">
          {slotsQ.data.map((slot) => {
            const slotKey = String(slot.milestone_id ?? "essay");
            const selectedFile = filesBySlot[slotKey] ?? null;
            const sub = slot.submission;

            return (
              <Card
                key={slotKey}
                title={`Mốc ${slot.sequence_no}: ${slot.milestone_name}`}
                actions={
                  <div className="flex flex-wrap items-center gap-2">
                    {slot.is_final && <Badge tone="info">Mốc cuối</Badge>}
                    {sub ? (
                      <Badge tone={sub.is_late ? "danger" : "success"}>
                        {sub.is_late ? "Đã nộp (Trễ hạn)" : "Đã nộp đúng hạn"}
                      </Badge>
                    ) : slot.is_overdue ? (
                      <Badge tone="danger">Quá hạn</Badge>
                    ) : (
                      <Badge tone="warning">Chưa nộp</Badge>
                    )}
                  </div>
                }
              >
                <div className="space-y-4 text-sm">
                  <p className="text-xs text-muted">
                    Hạn nộp: <span className="font-medium text-fg">{formatDateTime(slot.deadline)}</span>
                  </p>

                  {sub && (
                    <div className="rounded-lg border border-border bg-bg p-4 space-y-2">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div>
                          <p className="font-medium text-fg">{sub.original_filename}</p>
                          <p className="text-xs text-muted">
                            Nộp lúc: {formatDateTime(sub.submitted_at)}
                          </p>
                        </div>
                        <Button
                          size="sm"
                          variant="secondary"
                          icon={Download}
                          onClick={() => handleDownload(sub)}
                        >
                          Tải file
                        </Button>
                      </div>
                      {sub.feedback && (
                        <div className="border-t border-border pt-2">
                          <p className="text-xs font-semibold text-fg">Nhận xét của giảng viên:</p>
                          <p className="text-sm text-fg">{sub.feedback}</p>
                        </div>
                      )}
                    </div>
                  )}

                  <div className="flex flex-col gap-4 sm:flex-row sm:items-center">
                    <div className="flex-1">
                      <FileInput
                        accept=".pdf,.doc,.docx,.zip,.rar"
                        maxSizeMB={10}
                        value={selectedFile}
                        onChange={(file) =>
                          setFilesBySlot((prev) => ({ ...prev, [slotKey]: file }))
                        }
                      />
                    </div>
                    <Button
                      icon={Upload}
                      disabled={!selectedFile}
                      loading={uploadMut.isPending && confirmSlot?.key === slotKey}
                      onClick={() =>
                        setConfirmSlot({
                          key: slotKey,
                          milestoneId: slot.milestone_id,
                          milestoneName: slot.milestone_name,
                          file: selectedFile,
                          isReplace: !!sub,
                        })
                      }
                    >
                      {sub ? "Thay file mới" : "Nộp bài"}
                    </Button>
                  </div>
                </div>
              </Card>
            );
          })}
        </div>
      )}

      <ConfirmDialog
        open={!!confirmSlot}
        onClose={() => setConfirmSlot(null)}
        title={confirmSlot?.isReplace ? "Xác nhận thay file báo cáo" : "Xác nhận nộp bài"}
        message={`Bạn chắc chắn muốn nộp file "${confirmSlot?.file?.name}" cho "${confirmSlot?.milestoneName}"?`}
        confirmText="Xác nhận nộp"
        loading={uploadMut.isPending}
        onConfirm={() => {
          if (!confirmSlot) return;
          uploadMut.mutate({
            registrationId: Number(activeRegId),
            milestoneId: confirmSlot.milestoneId,
            file: confirmSlot.file,
          });
        }}
      />
    </div>
  );
}

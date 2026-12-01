/** Trang Thống kê & Duyệt công bố điểm của Quản lý (M6). */
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { BarChart3, CheckCircle2, Eye } from "lucide-react";
import { toast } from "sonner";

import Badge from "@/components/ui/Badge";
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
import { resultService } from "@/services/resultService";
import { getErrorMessage } from "@/utils/error";

export default function ManagerStatisticsPage() {
  const qc = useQueryClient();
  const [regType, setRegType] = useState("ESSAY"); // ESSAY | PROJECT
  const [selectedScopeId, setSelectedScopeId] = useState("");
  const [previewRegId, setPreviewRegId] = useState(null);
  const [publishTarget, setPublishTarget] = useState(null);

  const scopesQ = useQuery({
    queryKey: ["results", "scopes"],
    queryFn: resultService.listScopes,
  });

  const scopeList =
    regType === "ESSAY" ? scopesQ.data?.sections ?? [] : scopesQ.data?.periods ?? [];

  const activeScopeId =
    selectedScopeId && scopeList.some((s) => String(s.id) === selectedScopeId)
      ? selectedScopeId
      : scopeList[0]
        ? String(scopeList[0].id)
        : "";

  const statsQ = useQuery({
    queryKey: ["results", "statistics", regType, activeScopeId],
    queryFn: () => resultService.getStatistics(regType, Number(activeScopeId)),
    enabled: !!activeScopeId,
  });

  const pendingQ = useQuery({
    queryKey: ["results", "pending"],
    queryFn: resultService.listPendingPublication,
  });

  const previewGradingQ = useQuery({
    queryKey: ["results", "grading", previewRegId],
    queryFn: () => resultService.getGrading(previewRegId),
    enabled: !!previewRegId,
  });

  const publishMut = useMutation({
    mutationFn: resultService.publishResults,
    onSuccess: () => {
      toast.success("Đã công bố điểm thành công");
      qc.invalidateQueries({ queryKey: ["results", "pending"] });
      qc.invalidateQueries({ queryKey: ["results", "statistics"] });
      setPublishTarget(null);
    },
    onError: (err) => {
      toast.error(getErrorMessage(err));
      setPublishTarget(null);
    },
  });

  const stats = statsQ.data;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Thống kê & Công bố điểm"
        description="Theo dõi số sinh viên đạt theo lớp học phần hoặc đợt Đồ án, và duyệt công bố bảng điểm"
      />

      {/* Phần 1: Thống kê SV đạt / không đạt / chưa chấm */}
      <Card title="Thống kê kết quả sinh viên">
        <div className="space-y-6">
          {scopesQ.isLoading && <Spinner />}
          {scopesQ.isError && (
            <ErrorState message={getErrorMessage(scopesQ.error)} onRetry={scopesQ.refetch} />
          )}

          {scopesQ.data && (
            <div className="grid gap-4 sm:grid-cols-2">
              <Select
                label="Loại hình"
                required={false}
                value={regType}
                onChange={(e) => {
                  setRegType(e.target.value);
                  setSelectedScopeId("");
                }}
                options={[
                  { value: "ESSAY", label: "Tiểu luận (theo lớp học phần)" },
                  { value: "PROJECT", label: "Đồ án tốt nghiệp (theo đợt)" },
                ]}
              />
              <Select
                label={regType === "ESSAY" ? "Lớp học phần" : "Đợt Đồ án"}
                required={false}
                value={activeScopeId}
                onChange={(e) => setSelectedScopeId(e.target.value)}
                options={scopeList.map((s) => ({
                  value: String(s.id),
                  label: `${s.code} — ${s.name}`,
                }))}
              />
            </div>
          )}

          {activeScopeId && statsQ.isLoading && <Spinner />}
          {activeScopeId && statsQ.isError && (
            <ErrorState message={getErrorMessage(statsQ.error)} onRetry={statsQ.refetch} />
          )}

          {stats && (
            <div className="space-y-4">
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                <div className="rounded-xl border border-border bg-bg p-4">
                  <p className="text-xs text-muted">Tổng sinh viên</p>
                  <p className="mt-1 text-2xl font-semibold text-fg">{stats.total}</p>
                </div>
                <div className="rounded-xl border border-success/30 bg-success/10 p-4">
                  <p className="text-xs text-success">Đạt</p>
                  <p className="mt-1 text-2xl font-semibold text-success">{stats.passed}</p>
                </div>
                <div className="rounded-xl border border-danger/30 bg-danger/10 p-4">
                  <p className="text-xs text-danger">Không đạt</p>
                  <p className="mt-1 text-2xl font-semibold text-danger">{stats.failed}</p>
                </div>
                <div className="rounded-xl border border-warning/30 bg-warning/10 p-4">
                  <p className="text-xs text-warning">Chưa chấm</p>
                  <p className="mt-1 text-2xl font-semibold text-warning">{stats.ungraded}</p>
                </div>
              </div>

              <div className="rounded-xl border border-border bg-bg p-4">
                <div className="flex items-center justify-between text-sm">
                  <span className="font-medium text-fg">
                    Tỷ lệ đạt — {stats.scope_name}
                  </span>
                  <span className="font-semibold text-primary">{stats.pass_rate}%</span>
                </div>
                <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-border">
                  <div
                    className="h-full rounded-full bg-success transition-all"
                    style={{ width: `${Math.min(100, Math.max(0, stats.pass_rate))}%` }}
                  />
                </div>
              </div>
            </div>
          )}

          {!scopesQ.isLoading && scopeList.length === 0 && (
            <EmptyState icon={BarChart3} title="Chưa có lớp hoặc đợt nào để thống kê" />
          )}
        </div>
      </Card>

      {/* Phần 2: Duyệt công bố điểm */}
      <Card title="Hồ sơ đủ điểm chờ công bố">
        {pendingQ.isLoading && <Spinner />}
        {pendingQ.isError && (
          <ErrorState message={getErrorMessage(pendingQ.error)} onRetry={pendingQ.refetch} />
        )}
        {pendingQ.data?.length === 0 && (
          <EmptyState
            icon={CheckCircle2}
            title="Không có hồ sơ nào đang chờ công bố"
            description="Khi giảng viên nhập đủ điểm cho mọi thành viên của một hồ sơ, hồ sơ đó sẽ hiện tại đây."
          />
        )}
        {pendingQ.data?.length > 0 && (
          <DataTable
            rowKey="registration_id"
            rows={pendingQ.data}
            columns={[
              {
                key: "registration_type",
                header: "Loại",
                render: (r) => (
                  <Badge tone={r.registration_type === "ESSAY" ? "info" : "neutral"}>
                    {r.registration_type === "ESSAY" ? "Tiểu luận" : "Đồ án"}
                  </Badge>
                ),
              },
              {
                key: "topic_title",
                header: "Đề tài",
                render: (r) => (
                  <div>
                    <p className="font-medium text-fg">{r.topic_title}</p>
                    <p className="text-xs text-muted">
                      {r.scope_code} {r.group_name ? `• ${r.group_name}` : ""}
                    </p>
                  </div>
                ),
              },
              { key: "student_count", header: "Số SV" },
              { key: "pass_threshold", header: "Ngưỡng đạt" },
              {
                key: "actions",
                header: "",
                className: "text-right",
                render: (r) => (
                  <div className="inline-flex gap-2">
                    <Button
                      size="sm"
                      variant="secondary"
                      icon={Eye}
                      onClick={() => setPreviewRegId(r.registration_id)}
                    >
                      Xem điểm
                    </Button>
                    <Button
                      size="sm"
                      icon={CheckCircle2}
                      onClick={() => setPublishTarget(r)}
                    >
                      Công bố
                    </Button>
                  </div>
                ),
              },
            ]}
          />
        )}
      </Card>

      {/* Modal xem chi tiết điểm trước khi công bố */}
      <Modal
        open={!!previewRegId}
        onClose={() => setPreviewRegId(null)}
        title="Chi tiết bảng điểm hồ sơ"
        size="md"
        footer={
          <Button variant="secondary" onClick={() => setPreviewRegId(null)}>
            Đóng
          </Button>
        }
      >
        {previewGradingQ.isLoading && <Spinner />}
        {previewGradingQ.isError && (
          <ErrorState
            message={getErrorMessage(previewGradingQ.error)}
            onRetry={previewGradingQ.refetch}
          />
        )}
        {previewGradingQ.data && (
          <div className="space-y-4">
            <p className="text-sm font-medium text-fg">{previewGradingQ.data.topic_title}</p>
            <DataTable
              rowKey="student_id"
              rows={previewGradingQ.data.students}
              columns={[
                { key: "student_code", header: "Mã SV" },
                { key: "full_name", header: "Họ tên" },
                { key: "score", header: "Điểm" },
                {
                  key: "is_passed",
                  header: `Kết luận (≥ ${previewGradingQ.data.pass_threshold})`,
                  render: (s) => (
                    <Badge tone={s.is_passed ? "success" : "danger"}>
                      {s.is_passed ? "Đạt" : "Không đạt"}
                    </Badge>
                  ),
                },
              ]}
            />
          </div>
        )}
      </Modal>

      <ConfirmDialog
        open={!!publishTarget}
        onClose={() => setPublishTarget(null)}
        title="Xác nhận công bố điểm"
        message={`Công bố điểm cho hồ sơ "${publishTarget?.topic_title}" (${publishTarget?.student_count} sinh viên)? Sau khi công bố, giảng viên sẽ không thể sửa điểm và sinh viên sẽ nhìn thấy kết quả ngay.`}
        confirmText="Công bố ngay"
        loading={publishMut.isPending}
        onConfirm={() => publishTarget && publishMut.mutate(publishTarget.registration_id)}
      />
    </div>
  );
}

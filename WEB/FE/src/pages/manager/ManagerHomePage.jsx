/** Trang chủ Quản lý: tổng quan số lớp, đợt Đồ án và danh sách hồ sơ đủ điểm đang chờ công bố. */
import { useNavigate } from "react-router";
import { useQuery } from "@tanstack/react-query";
import { ArrowRight, BarChart3, BookOpen, CalendarClock, CheckCircle2 } from "lucide-react";

import Badge from "@/components/ui/Badge";
import Button from "@/components/ui/Button";
import Card from "@/components/ui/Card";
import DataTable from "@/components/ui/DataTable";
import EmptyState from "@/components/ui/EmptyState";
import ErrorState from "@/components/ui/ErrorState";
import PageHeader from "@/components/ui/PageHeader";
import Spinner from "@/components/ui/Spinner";
import { ROUTES } from "@/constants/routes";
import { resultService } from "@/services/resultService";
import { useAuthStore } from "@/stores/authStore";
import { getErrorMessage } from "@/utils/error";

export default function ManagerHomePage() {
  const navigate = useNavigate();
  const account = useAuthStore((s) => s.account);

  const scopesQ = useQuery({
    queryKey: ["results", "scopes"],
    queryFn: resultService.listScopes,
  });
  const pendingQ = useQuery({
    queryKey: ["results", "pending"],
    queryFn: resultService.listPendingPublication,
  });

  const isLoading = scopesQ.isLoading || pendingQ.isLoading;
  const firstError = scopesQ.error || pendingQ.error;

  const sections = scopesQ.data?.sections ?? [];
  const periods = scopesQ.data?.periods ?? [];
  const pending = pendingQ.data ?? [];

  return (
    <div className="space-y-6">
      <PageHeader
        title={`Xin chào, ${account?.full_name || account?.email}`}
        description="Tổng quan đào tạo: các lớp Tiểu luận, đợt Đồ án tốt nghiệp và hồ sơ chờ công bố điểm"
        actions={
          <Button size="sm" icon={BarChart3} onClick={() => navigate(ROUTES.MANAGER.STATISTICS)}>
            Thống kê &amp; Công bố điểm
          </Button>
        }
      />

      {isLoading && <Spinner />}
      {!isLoading && firstError && (
        <ErrorState
          message={getErrorMessage(firstError)}
          onRetry={() => {
            scopesQ.refetch();
            pendingQ.refetch();
          }}
        />
      )}

      {!isLoading && !firstError && (
        <>
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="rounded-xl border border-border bg-surface p-4 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-xs text-muted">Lớp học phần Tiểu luận</p>
                <BookOpen className="h-4 w-4 text-primary" />
              </div>
              <p className="mt-2 text-2xl font-semibold text-fg">{sections.length}</p>
              <p className="mt-1 text-xs text-muted">Đang quản lý trong hệ thống</p>
            </div>

            <div className="rounded-xl border border-border bg-surface p-4 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-xs text-muted">Đợt Đồ án tốt nghiệp</p>
                <CalendarClock className="h-4 w-4 text-info" />
              </div>
              <p className="mt-2 text-2xl font-semibold text-fg">{periods.length}</p>
              <p className="mt-1 text-xs text-muted">Theo học kỳ &amp; năm học</p>
            </div>

            <div className="rounded-xl border border-warning/30 bg-warning/10 p-4 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-xs text-warning">Chờ duyệt công bố điểm</p>
                <CheckCircle2 className="h-4 w-4 text-warning" />
              </div>
              <p className="mt-2 text-2xl font-semibold text-warning">{pending.length}</p>
              <p className="mt-1 text-xs text-warning">Hồ sơ đã nhập đủ điểm thành viên</p>
            </div>
          </div>

          <Card
            title="Hồ sơ đủ điểm đang chờ công bố"
            actions={
              <Button
                size="sm"
                variant="ghost"
                icon={ArrowRight}
                onClick={() => navigate(ROUTES.MANAGER.STATISTICS)}
              >
                Đi tới công bố &amp; thống kê
              </Button>
            }
          >
            {pending.length === 0 ? (
              <EmptyState
                icon={CheckCircle2}
                title="Không có hồ sơ nào chờ công bố"
                description="Tất cả bảng điểm đã chấm đủ đều đã được công bố cho sinh viên."
              />
            ) : (
              <DataTable
                rowKey="registration_id"
                rows={pending}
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
                ]}
              />
            )}
          </Card>
        </>
      )}
    </div>
  );
}

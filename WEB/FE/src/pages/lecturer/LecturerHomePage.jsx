/** Trang chủ Giảng viên: tổng quan lớp phụ trách, hồ sơ chờ duyệt và sinh viên Đồ án đang hướng dẫn. */
import { useNavigate } from "react-router";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowRight,
  BookOpen,
  CalendarClock,
  ClipboardCheck,
  ClipboardList,
  Users,
} from "lucide-react";

import Badge from "@/components/ui/Badge";
import Button from "@/components/ui/Button";
import Card from "@/components/ui/Card";
import DataTable from "@/components/ui/DataTable";
import EmptyState from "@/components/ui/EmptyState";
import ErrorState from "@/components/ui/ErrorState";
import PageHeader from "@/components/ui/PageHeader";
import Spinner from "@/components/ui/Spinner";
import StatusBadge from "@/components/ui/StatusBadge";
import { ROUTES } from "@/constants/routes";
import { essayService } from "@/services/essayService";
import { projectService } from "@/services/projectService";
import { useAuthStore } from "@/stores/authStore";
import { getErrorMessage } from "@/utils/error";
import { formatDateTime } from "@/utils/format";

export default function LecturerHomePage() {
  const navigate = useNavigate();
  const account = useAuthStore((s) => s.account);

  const sectionsQ = useQuery({
    queryKey: ["essay", "sections"],
    queryFn: essayService.listSections,
  });
  const essayRegsQ = useQuery({
    queryKey: ["essay", "registrations", "lecturer", ""],
    queryFn: () => essayService.listRegistrations(),
  });
  const projectRegsQ = useQuery({
    queryKey: ["project", "registrations", "lecturer", ""],
    queryFn: () => projectService.listRegistrations(),
  });
  const assignmentsQ = useQuery({
    queryKey: ["project", "assignments", "lecturer"],
    queryFn: () => projectService.listAssignments(),
  });

  const isLoading =
    sectionsQ.isLoading ||
    essayRegsQ.isLoading ||
    projectRegsQ.isLoading ||
    assignmentsQ.isLoading;

  const firstError =
    sectionsQ.error || essayRegsQ.error || projectRegsQ.error || assignmentsQ.error;

  const sections = sectionsQ.data ?? [];
  const essayRegs = essayRegsQ.data ?? [];
  const projectRegs = projectRegsQ.data ?? [];
  const assignments = assignmentsQ.data ?? [];

  const pendingList = [
    ...essayRegs
      .filter((r) => r.status === "PENDING")
      .map((r) => ({ ...r, _type: "Tiểu luận" })),
    ...projectRegs
      .filter((r) => r.status === "PENDING")
      .map((r) => ({ ...r, _type: "Đồ án" })),
  ];

  const approvedCount =
    essayRegs.filter((r) => r.status === "APPROVED").length +
    projectRegs.filter((r) => r.status === "APPROVED").length;

  return (
    <div className="space-y-6">
      <PageHeader
        title={`Xin chào, ${account?.full_name || account?.email}`}
        description="Tổng quan lớp Tiểu luận phụ trách, hồ sơ chờ duyệt và sinh viên Đồ án đang hướng dẫn"
        actions={
          <div className="flex flex-wrap gap-2">
            <Button
              size="sm"
              icon={ClipboardCheck}
              onClick={() => navigate(ROUTES.LECTURER.REGISTRATIONS)}
            >
              Duyệt đề tài ({pendingList.length})
            </Button>
            <Button
              size="sm"
              variant="secondary"
              icon={ClipboardList}
              onClick={() => navigate(ROUTES.LECTURER.SUBMISSIONS)}
            >
              Chấm điểm
            </Button>
          </div>
        }
      />

      {isLoading && <Spinner />}
      {!isLoading && firstError && (
        <ErrorState
          message={getErrorMessage(firstError)}
          onRetry={() => {
            sectionsQ.refetch();
            essayRegsQ.refetch();
            projectRegsQ.refetch();
            assignmentsQ.refetch();
          }}
        />
      )}

      {!isLoading && !firstError && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-xl border border-border bg-surface p-4 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-xs text-muted">Lớp học phần</p>
                <BookOpen className="h-4 w-4 text-primary" />
              </div>
              <p className="mt-2 text-2xl font-semibold text-fg">{sections.length}</p>
              <p className="mt-1 text-xs text-muted">Đang phụ trách Tiểu luận</p>
            </div>

            <div className="rounded-xl border border-warning/30 bg-warning/10 p-4 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-xs text-warning">Hồ sơ chờ duyệt</p>
                <ClipboardCheck className="h-4 w-4 text-warning" />
              </div>
              <p className="mt-2 text-2xl font-semibold text-warning">{pendingList.length}</p>
              <p className="mt-1 text-xs text-warning">Cần xử lý duyệt / từ chối</p>
            </div>

            <div className="rounded-xl border border-border bg-surface p-4 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-xs text-muted">SV hướng dẫn Đồ án</p>
                <Users className="h-4 w-4 text-info" />
              </div>
              <p className="mt-2 text-2xl font-semibold text-fg">{assignments.length}</p>
              <p className="mt-1 text-xs text-muted">Đã nhận làm GVHD chính thức</p>
            </div>

            <div className="rounded-xl border border-border bg-surface p-4 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-xs text-muted">Hồ sơ đã duyệt</p>
                <ClipboardList className="h-4 w-4 text-success" />
              </div>
              <p className="mt-2 text-2xl font-semibold text-fg">{approvedCount}</p>
              <p className="mt-1 text-xs text-muted">Tiểu luận &amp; Đồ án</p>
            </div>
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <Card
              title="Hồ sơ đang chờ duyệt"
              actions={
                <Button
                  size="sm"
                  variant="ghost"
                  icon={ArrowRight}
                  onClick={() => navigate(ROUTES.LECTURER.REGISTRATIONS)}
                >
                  Xử lý ngay
                </Button>
              }
            >
              {pendingList.length === 0 ? (
                <EmptyState
                  icon={ClipboardCheck}
                  title="Không có hồ sơ nào chờ duyệt"
                  description="Tất cả đề xuất gửi tới bạn đã được xử lý."
                />
              ) : (
                <DataTable
                  rowKey="id"
                  rows={pendingList}
                  columns={[
                    {
                      key: "topic_title",
                      header: "Đề tài",
                      render: (r) => (
                        <div>
                          <div className="flex items-center gap-2">
                            <Badge tone={r._type === "Tiểu luận" ? "info" : "neutral"}>
                              {r._type}
                            </Badge>
                            <span className="font-medium text-fg">{r.topic_title}</span>
                          </div>
                          <p className="mt-1 text-xs text-muted">
                            {r.submitter.student_code} — {r.submitter.full_name} •{" "}
                            {formatDateTime(r.submitted_at)}
                          </p>
                        </div>
                      ),
                    },
                    {
                      key: "status",
                      header: "Trạng thái",
                      className: "text-right",
                      render: (r) => <StatusBadge status={r.status} />,
                    },
                  ]}
                />
              )}
            </Card>

            <Card
              title="Sinh viên Đồ án đang hướng dẫn"
              actions={
                <Button
                  size="sm"
                  variant="ghost"
                  icon={CalendarClock}
                  onClick={() => navigate(ROUTES.LECTURER.MILESTONES)}
                >
                  Quản lý mốc
                </Button>
              }
            >
              {assignments.length === 0 ? (
                <EmptyState
                  icon={Users}
                  title="Chưa có sinh viên Đồ án nào"
                  description="Duyệt đề xuất Đồ án để nhận làm giảng viên hướng dẫn."
                />
              ) : (
                <DataTable
                  rowKey="id"
                  rows={assignments}
                  columns={[
                    {
                      key: "student_name",
                      header: "Sinh viên",
                      render: (a) => (
                        <div>
                          <p className="font-medium text-fg">
                            {a.student_code} — {a.student_name}
                          </p>
                          <p className="text-xs text-muted">{a.topic_title ?? a.period_name}</p>
                        </div>
                      ),
                    },
                    {
                      key: "period_code",
                      header: "Đợt",
                      className: "text-right",
                      render: (a) => <Badge tone="neutral">{a.period_code}</Badge>,
                    },
                  ]}
                />
              )}
            </Card>
          </div>
        </>
      )}
    </div>
  );
}

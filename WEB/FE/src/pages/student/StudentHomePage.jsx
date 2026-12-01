/** Trang chủ Sinh viên: tổng quan lớp học phần, hồ sơ đề tài, mốc nộp Đồ án & điểm đã công bố. */
import { useNavigate } from "react-router";
import { useQuery } from "@tanstack/react-query";
import { ArrowRight, BookOpen, CalendarClock, FileText, Trophy, Upload } from "lucide-react";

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
import { milestoneService } from "@/services/milestoneService";
import { projectService } from "@/services/projectService";
import { resultService } from "@/services/resultService";
import { useAuthStore } from "@/stores/authStore";
import { getErrorMessage } from "@/utils/error";
import { formatDateTime } from "@/utils/format";

export default function StudentHomePage() {
  const navigate = useNavigate();
  const account = useAuthStore((s) => s.account);

  const sectionsQ = useQuery({
    queryKey: ["essay", "sections"],
    queryFn: essayService.listSections,
  });
  const essayRegsQ = useQuery({
    queryKey: ["essay", "registrations"],
    queryFn: () => essayService.listRegistrations(),
  });
  const projectRegsQ = useQuery({
    queryKey: ["project", "registrations"],
    queryFn: () => projectService.listRegistrations(),
  });
  const milestonesQ = useQuery({
    queryKey: ["milestones", "mine"],
    queryFn: () => milestoneService.list(),
  });
  const resultsQ = useQuery({
    queryKey: ["results", "me"],
    queryFn: resultService.listMyResults,
  });

  const isLoading =
    sectionsQ.isLoading ||
    essayRegsQ.isLoading ||
    projectRegsQ.isLoading ||
    milestonesQ.isLoading ||
    resultsQ.isLoading;

  const firstError =
    sectionsQ.error || essayRegsQ.error || projectRegsQ.error || milestonesQ.error || resultsQ.error;

  const sections = sectionsQ.data ?? [];
  const projectRegs = projectRegsQ.data ?? [];
  const essayRegs = essayRegsQ.data ?? [];
  const milestones = milestonesQ.data ?? [];
  const results = resultsQ.data ?? [];

  const overdueCount = milestones.filter((m) => m.is_overdue).length;
  const approvedCount =
    essayRegs.filter((r) => r.status === "APPROVED").length +
    projectRegs.filter((r) => r.status === "APPROVED").length;

  return (
    <div className="space-y-6">
      <PageHeader
        title={`Xin chào, ${account?.full_name || account?.email}`}
        description="Tổng quan tiến độ Tiểu luận, Đồ án tốt nghiệp, mốc nộp và kết quả của bạn"
        actions={
          <div className="flex flex-wrap gap-2">
            <Button size="sm" icon={FileText} onClick={() => navigate(ROUTES.STUDENT.REGISTRATIONS)}>
              Đăng ký đề tài
            </Button>
            <Button
              size="sm"
              variant="secondary"
              icon={Upload}
              onClick={() => navigate(ROUTES.STUDENT.SUBMISSIONS)}
            >
              Nộp bài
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
            milestonesQ.refetch();
            resultsQ.refetch();
          }}
        />
      )}

      {!isLoading && !firstError && (
        <>
          {/* 4 thẻ số liệu tổng quan */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-xl border border-border bg-surface p-4 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-xs text-muted">Lớp học phần</p>
                <BookOpen className="h-4 w-4 text-primary" />
              </div>
              <p className="mt-2 text-2xl font-semibold text-fg">{sections.length}</p>
              <p className="mt-1 text-xs text-muted">
                {sections.filter((s) => s.is_registration_open).length} lớp đang mở đăng ký
              </p>
            </div>

            <div className="rounded-xl border border-border bg-surface p-4 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-xs text-muted">Hồ sơ đã duyệt</p>
                <FileText className="h-4 w-4 text-success" />
              </div>
              <p className="mt-2 text-2xl font-semibold text-fg">{approvedCount}</p>
              <p className="mt-1 text-xs text-muted">
                {projectRegs.length} hồ sơ Đồ án • {essayRegs.length} hồ sơ Tiểu luận
              </p>
            </div>

            <div className="rounded-xl border border-border bg-surface p-4 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-xs text-muted">Mốc nộp Đồ án</p>
                <CalendarClock className="h-4 w-4 text-warning" />
              </div>
              <p className="mt-2 text-2xl font-semibold text-fg">{milestones.length}</p>
              <p className="mt-1 text-xs text-muted">
                {overdueCount > 0 ? `${overdueCount} mốc quá hạn chưa nộp` : "Không có mốc quá hạn"}
              </p>
            </div>

            <div className="rounded-xl border border-border bg-surface p-4 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-xs text-muted">Điểm đã công bố</p>
                <Trophy className="h-4 w-4 text-info" />
              </div>
              <p className="mt-2 text-2xl font-semibold text-fg">{results.length}</p>
              <p className="mt-1 text-xs text-muted">
                {results.filter((r) => r.is_passed).length} kết quả đạt
              </p>
            </div>
          </div>

          {/* 2 khối nội dung chính */}
          <div className="grid gap-6 lg:grid-cols-2">
            <Card
              title="Mốc nộp Đồ án của tôi"
              actions={
                <Button
                  size="sm"
                  variant="ghost"
                  icon={ArrowRight}
                  onClick={() => navigate(ROUTES.STUDENT.SUBMISSIONS)}
                >
                  Nộp bài
                </Button>
              }
            >
              {milestones.length === 0 ? (
                <EmptyState
                  icon={CalendarClock}
                  title="Chưa có mốc nộp Đồ án"
                  description="Mốc nộp sẽ hiện ra sau khi đề xuất Đồ án của bạn được duyệt và GVHD thiết lập."
                />
              ) : (
                <DataTable
                  rowKey="id"
                  rows={milestones}
                  columns={[
                    {
                      key: "milestone_name",
                      header: "Mốc",
                      render: (m) => (
                        <div>
                          <p className="font-medium text-fg">{m.milestone_name}</p>
                          <p className="text-xs text-muted">Hạn: {formatDateTime(m.deadline)}</p>
                        </div>
                      ),
                    },
                    {
                      key: "status",
                      header: "Trạng thái",
                      className: "text-right",
                      render: (m) =>
                        m.has_submission ? (
                          <Badge tone={m.is_late ? "danger" : "success"}>
                            {m.is_late ? "Nộp trễ" : "Đã nộp"}
                          </Badge>
                        ) : m.is_overdue ? (
                          <Badge tone="danger">Quá hạn</Badge>
                        ) : (
                          <Badge tone="warning">Chưa nộp</Badge>
                        ),
                    },
                  ]}
                />
              )}
            </Card>

            <Card
              title="Hồ sơ Đồ án & Điểm gần đây"
              actions={
                <Button
                  size="sm"
                  variant="ghost"
                  icon={ArrowRight}
                  onClick={() => navigate(ROUTES.STUDENT.RESULT)}
                >
                  Xem kết quả
                </Button>
              }
            >
              {projectRegs.length === 0 && results.length === 0 ? (
                <EmptyState
                  icon={FileText}
                  title="Chưa có hồ sơ Đồ án hay điểm nào"
                  action={
                    <Button size="sm" onClick={() => navigate(ROUTES.STUDENT.REGISTRATIONS)}>
                      Đăng ký ngay
                    </Button>
                  }
                />
              ) : (
                <div className="space-y-4">
                  {projectRegs.map((r) => (
                    <div
                      key={`proj-${r.id}`}
                      className="flex items-start justify-between gap-2 rounded-lg border border-border bg-bg p-3 text-sm"
                    >
                      <div className="min-w-0">
                        <p className="truncate font-medium text-fg">{r.topic_title}</p>
                        <p className="text-xs text-muted">
                          Đồ án {r.period_code} • GV:{" "}
                          {r.proposed_lecturer?.full_name ?? "Chưa rõ"}
                        </p>
                      </div>
                      <StatusBadge status={r.status} />
                    </div>
                  ))}
                  {results.map((res) => (
                    <div
                      key={`res-${res.registration_id}`}
                      className="flex items-center justify-between gap-2 rounded-lg border border-border bg-bg p-3 text-sm"
                    >
                      <div className="min-w-0">
                        <p className="truncate font-medium text-fg">{res.topic_title}</p>
                        <p className="text-xs text-muted">
                          Điểm: <span className="font-semibold text-fg">{res.score}</span> (Ngưỡng{" "}
                          {res.pass_threshold})
                        </p>
                      </div>
                      <Badge tone={res.is_passed ? "success" : "danger"}>
                        {res.is_passed ? "Đạt" : "Không đạt"}
                      </Badge>
                    </div>
                  ))}
                </div>
              )}
            </Card>
          </div>
        </>
      )}
    </div>
  );
}

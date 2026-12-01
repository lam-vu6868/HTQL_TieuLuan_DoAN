/** Trang Kết quả của Sinh viên: chỉ hiển thị điểm đã được Quản lý công bố (PUBLISHED). */
import { useQuery } from "@tanstack/react-query";
import { Trophy } from "lucide-react";

import Badge from "@/components/ui/Badge";
import Card from "@/components/ui/Card";
import DataTable from "@/components/ui/DataTable";
import EmptyState from "@/components/ui/EmptyState";
import ErrorState from "@/components/ui/ErrorState";
import PageHeader from "@/components/ui/PageHeader";
import Spinner from "@/components/ui/Spinner";
import { resultService } from "@/services/resultService";
import { getErrorMessage } from "@/utils/error";
import { formatDateTime } from "@/utils/format";

export default function StudentResultPage() {
  const { data, isLoading, isError, error, refetch } = useQuery({
    queryKey: ["results", "me"],
    queryFn: resultService.listMyResults,
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title="Kết quả của tôi"
        description="Hiển thị điểm Tiểu luận và Đồ án tốt nghiệp sau khi Quản lý duyệt công bố"
      />

      {isLoading && <Spinner />}
      {isError && <ErrorState message={getErrorMessage(error)} onRetry={refetch} />}
      {data?.length === 0 && (
        <EmptyState
          icon={Trophy}
          title="Chưa có điểm nào được công bố"
          description="Điểm của bạn sẽ xuất hiện tại đây ngay sau khi giảng viên chấm và Quản lý duyệt công bố."
        />
      )}

      {data?.length > 0 && (
        <Card title="Bảng điểm đã công bố">
          <DataTable
            rowKey="registration_id"
            rows={data}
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
                    <p className="text-xs text-muted">{r.scope_name}</p>
                  </div>
                ),
              },
              {
                key: "score",
                header: "Điểm",
                render: (r) => <span className="font-semibold text-fg">{r.score}</span>,
              },
              {
                key: "pass_threshold",
                header: "Ngưỡng đạt",
                render: (r) => r.pass_threshold,
              },
              {
                key: "is_passed",
                header: "Kết luận",
                render: (r) => (
                  <Badge tone={r.is_passed ? "success" : "danger"}>
                    {r.is_passed ? "Đạt" : "Không đạt"}
                  </Badge>
                ),
              },
              {
                key: "published_at",
                header: "Công bố lúc",
                render: (r) => formatDateTime(r.published_at),
              },
            ]}
          />
        </Card>
      )}
    </div>
  );
}

import clsx from "clsx";
import Spinner from "./Spinner";
import EmptyState from "./EmptyState";

export default function DataTable({ columns, rows, loading, emptyText = "Chưa có dữ liệu", rowKey = "id" }) {
  if (loading) return <Spinner />;
  if (!rows || rows.length === 0) return <EmptyState title={emptyText} />;

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border text-left text-xs uppercase text-muted">
            {columns.map((c) => (
              <th key={c.key} className={clsx("px-3 py-2 font-medium", c.className)}>
                {c.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, idx) => (
            <tr key={row[rowKey] ?? idx} className="border-b border-border last:border-0">
              {columns.map((c) => (
                <td key={c.key} className={clsx("px-3 py-2", c.className)}>
                  {c.render ? c.render(row) : row[c.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

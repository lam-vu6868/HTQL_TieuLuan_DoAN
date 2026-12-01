export default function EmptyState({ icon: Icon, title, description, action }) {
  return (
    <div className="flex flex-col items-center justify-center gap-2 rounded-xl border border-dashed border-border bg-surface p-8 text-center">
      {Icon && <Icon className="h-8 w-8 text-muted" />}
      <p className="text-sm font-medium">{title}</p>
      {description && <p className="text-xs text-muted">{description}</p>}
      {action && <div className="mt-2">{action}</div>}
    </div>
  );
}

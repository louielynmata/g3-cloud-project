export default function CleanupConfirmModal({
  isOpen,
  value,
  error,
  isSubmitting,
  confirmationText,
  onChange,
  onCancel,
  onConfirm,
}) {
  if (!isOpen) {
    return null;
  }

  const canConfirm = value.trim() === confirmationText && !isSubmitting;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/55 px-4">
      <div className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-2xl">
        <h3 className="text-xl font-semibold text-slate-900">
          Delete Resource Group?
        </h3>
        <p className="mt-3 text-sm text-slate-600">
          This is a frontend confirmation only. It isn't hoooked to backend.
        </p>
        <p className="mt-4 text-sm text-slate-700">
          To continue, type{" "}
          <span className="font-semibold">{confirmationText}</span>.
        </p>

        <input
          type="text"
          value={value}
          onChange={onChange}
          className="mt-3 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-red-500"
          placeholder={confirmationText}
          autoFocus
        />

        {error && <p className="mt-3 text-sm text-red-600">{error}</p>}

        <div className="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <button
            type="button"
            onClick={onCancel}
            disabled={isSubmitting}
            className="rounded-md border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-60"
          >
            Cancel
          </button>
          <button
            type="button"
            onClick={onConfirm}
            disabled={!canConfirm}
            className="rounded-md bg-red-600 px-4 py-2 text-sm font-medium text-white hover:bg-red-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isSubmitting ? "Confirming..." : "Confirm Delete"}
          </button>
        </div>
      </div>
    </div>
  );
}

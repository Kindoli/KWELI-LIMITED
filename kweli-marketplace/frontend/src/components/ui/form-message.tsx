import type { FormState } from "@/lib/use-form";

/** A problem with the whole form, or the good news. Problems with one field appear beside that field. */
export function FormMessage({ problem, success }: Omit<FormState, "busy">) {
  const hasFields = problem && Object.keys(problem.fields).length > 0;
  return (
    <>
      {problem && !hasFields && (
        <p role="alert" tabIndex={-1} data-form-problem className="rounded border border-danger-700 bg-white p-3 text-sm font-semibold text-danger-700">
          {problem.message}
        </p>
      )}
      <p role="status" className={success ? "rounded border border-green-900 bg-white p-3 text-sm font-semibold text-green-900" : "sr-only"}>
        {success}
      </p>
    </>
  );
}

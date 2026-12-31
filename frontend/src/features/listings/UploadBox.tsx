import { useId } from "react";
import type { Upload, useUploads } from "./use-uploads";

type Props = { label: string; hint: string; accept: string[]; multiple?: boolean; state: ReturnType<typeof useUploads> };

/** A box to choose files, with the progress of each one below it. */
export function UploadBox({ label, hint, accept, multiple, state }: Props) {
  const id = useId();
  return (
    <div className="grid gap-3">
      <div className="grid gap-1.5 rounded border border-dashed border-ink-600 bg-white p-4">
        <label htmlFor={id} className="text-sm font-semibold">
          {label}
        </label>
        <p id={`${id}-hint`} className="text-sm text-ink-600">
          {hint}
        </p>
        <input
          id={id}
          type="file"
          accept={accept.join(",")}
          multiple={multiple}
          aria-describedby={`${id}-hint`}
          onChange={(event) => {
            state.add(event.target.files ?? []);
            event.target.value = ""; // so the same file can be chosen again
          }}
          className="min-h-11 w-full text-sm file:mr-3 file:min-h-11 file:cursor-pointer file:rounded file:border-0 file:bg-green-900 file:px-4 file:font-semibold file:text-white"
        />
      </div>
      {state.uploads.length > 0 && (
        <ul aria-label="Uploads" className="grid gap-2">
          {state.uploads.map((upload) => (
            <UploadRow key={upload.id} upload={upload} state={state} />
          ))}
        </ul>
      )}
    </div>
  );
}

function UploadRow({ upload, state }: { upload: Upload; state: Props["state"] }) {
  const name = upload.file.name;
  const link = "min-h-11 px-2 text-sm font-semibold text-bronze-700 underline underline-offset-2";
  return (
    <li className="rounded border border-green-900/20 bg-white p-3 text-sm">
      <p className="break-all font-semibold">{name}</p>
      {upload.problem ? (
        <>
          <p role="alert" className="mt-1 text-danger-700">
            {upload.problem}
          </p>
          <button type="button" className={link} aria-label={`Try again: ${name}`} onClick={() => state.retry(upload)}>
            Try again
          </button>
          <button type="button" className={link} aria-label={`Remove from the list: ${name}`} onClick={() => state.dismiss(upload.id)}>
            Remove
          </button>
        </>
      ) : (
        <div className="mt-2 flex items-center gap-3">
          <progress aria-label={`Upload of ${name}`} max={100} value={upload.percent} className="h-2 w-full accent-green-900" />
          <span className="w-20 shrink-0 text-right">{upload.percent < 100 ? `${upload.percent}%` : "Checking"}</span>
        </div>
      )}
    </li>
  );
}

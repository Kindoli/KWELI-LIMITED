"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { SelectField } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import { DOCUMENT_TYPES, toChoices } from "@/features/properties/labels";
import { send, type Listing, type PrivateDocument } from "@/lib/api-client";
import { DOCUMENT_FILE_TYPES, uploadFile } from "@/lib/upload";
import { useAction } from "@/lib/use-form";
import { UploadBox } from "./UploadBox";
import { useUploads } from "./use-uploads";

const SCAN: Record<PrivateDocument["scan_status"], string> = {
  pending: "Waiting for the virus scan",
  clean: "Safe",
  infected: "Refused, because it contains a virus",
  failed: "The virus scan did not finish",
};

export function DocumentsSection({ listing }: { listing: Listing }) {
  const router = useRouter();
  const [type, setType] = useState<string>("certificate_of_title");
  const { run, busy, problem } = useAction();
  const uploads = useUploads(async (file, onProgress) => {
    const upload_key = await uploadFile("property_document", file, onProgress);
    await send("POST", `/properties/${listing.id}/documents`, { upload_key, document_type: type, filename: file.name });
  });
  return (
    <section aria-labelledby="documents-title" className="mt-10 grid gap-5 border-t border-green-900/20 pt-8">
      <div>
        <h2 id="documents-title" className="text-xl font-semibold">
          Private documents
        </h2>
        <p className="mt-2 leading-relaxed">
          Only you and the KWELI reviewer can use these. They never appear on the public page. You can also add them later.
        </p>
      </div>
      <SelectField label="Kind of document" value={type} onChange={(event) => setType(event.target.value)} disabled={uploads.busy}>
        {toChoices(DOCUMENT_TYPES).map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </SelectField>
      <UploadBox label="Add a document" hint="PDF, JPEG or PNG, at most 15 MB." accept={DOCUMENT_FILE_TYPES} state={uploads} />
      <FormMessage problem={problem} success={undefined} />
      {listing.documents.length > 0 && (
        <ul aria-label="Documents" className="grid gap-3">
          {listing.documents.map((document) => (
            <li key={document.id} className="flex flex-wrap items-center justify-between gap-3 rounded border border-green-900/20 bg-white p-4 text-sm">
              <div className="min-w-0">
                <p className="font-semibold">{DOCUMENT_TYPES[document.document_type]}</p>
                <p className="break-all">{document.original_filename}</p>
                <p className="text-ink-600">{SCAN[document.scan_status]}</p>
              </div>
              <Button
                variant="outline"
                aria-label={`Delete ${document.original_filename}`}
                disabled={busy}
                onClick={() =>
                  run(async () => {
                    await send("DELETE", `/properties/${listing.id}/documents/${document.id}`);
                    router.refresh();
                  })
                }
              >
                Delete
              </Button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

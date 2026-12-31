"use client";

import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { ApiError } from "@/lib/api-client";

export type Upload = { id: number; file: File; percent: number; problem?: string };

/** Sends files one after another, which suits slow connections. A failed file waits for "Try again". */
export function useUploads(sendOne: (file: File, onProgress: (percent: number) => void) => Promise<void>) {
  const router = useRouter();
  const [uploads, setUploads] = useState<Upload[]>([]);
  const queue = useRef<Promise<void>>(Promise.resolve());
  const lastId = useRef(0);

  const update = (id: number, change: Partial<Upload>) =>
    setUploads((all) => all.map((upload) => (upload.id === id ? { ...upload, ...change } : upload)));
  const dismiss = (id: number) => setUploads((all) => all.filter((upload) => upload.id !== id));

  function enqueue({ id, file }: Pick<Upload, "id" | "file">) {
    queue.current = queue.current.then(async () => {
      try {
        await sendOne(file, (percent) => update(id, { percent }));
        dismiss(id);
        router.refresh();
      } catch (error) {
        const problem = error instanceof ApiError ? error.message : "Something went wrong. Please try again.";
        update(id, { problem });
      }
    });
  }

  function add(files: Iterable<File>) {
    const added = Array.from(files, (file) => ({ id: ++lastId.current, file, percent: 0 }));
    setUploads((all) => [...all, ...added]);
    added.forEach(enqueue);
  }

  function retry(upload: Upload) {
    update(upload.id, { percent: 0, problem: undefined });
    enqueue(upload);
  }

  return { uploads, add, retry, dismiss, busy: uploads.some((upload) => !upload.problem) };
}

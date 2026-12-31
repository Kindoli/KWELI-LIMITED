import { ApiError, send } from "./api-client";

type Purpose = "property_image" | "property_document";
type Link = { upload_key: string; upload_url: string };

export const PHOTO_TYPES = ["image/jpeg", "image/png", "image/webp"];
export const DOCUMENT_FILE_TYPES = ["application/pdf", "image/jpeg", "image/png"];

/** Asks for a private link, then sends the file straight to storage. Returns the key to attach it with. */
export async function uploadFile(purpose: Purpose, file: File, onProgress: (percent: number) => void): Promise<string> {
  const link = await send<Link>("POST", "/uploads", { purpose, content_type: file.type || "unknown", size_bytes: file.size });
  await put(link.upload_url, file, onProgress);
  return link.upload_key;
}

/** fetch cannot report progress while sending, so this uses the older XMLHttpRequest. */
function put(url: string, file: File, onProgress: (percent: number) => void): Promise<void> {
  return new Promise((resolve, reject) => {
    const fail = () => reject(new ApiError(0, "upload_failed", "The upload stopped. Check your connection and try again."));
    const request = new XMLHttpRequest();
    request.open("PUT", url);
    request.setRequestHeader("x-ms-blob-type", "BlockBlob");
    request.upload.onprogress = (event) => event.lengthComputable && onProgress(Math.round((event.loaded / event.total) * 100));
    request.onload = () => (request.status === 201 ? resolve() : fail());
    request.onerror = fail;
    request.send(file);
  });
}

import { useRef, useState } from "react";

const ALLOWED_TYPES = ["image/jpeg", "image/jpg", "image/png", "image/webp"];
const MAX_SIZE_BYTES = 10 * 1024 * 1024;

export default function UploadArea({ onFileSelected, previewUrl, disabled }) {
  const inputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);
  const [error, setError] = useState("");

  function validateAndSelect(file) {
    if (!file) return;
    if (!ALLOWED_TYPES.includes(file.type)) {
      setError("jpg, jpeg, png, webp 파일만 업로드할 수 있습니다.");
      return;
    }
    if (file.size > MAX_SIZE_BYTES) {
      setError("파일 크기는 10MB를 초과할 수 없습니다.");
      return;
    }
    setError("");
    onFileSelected(file);
  }

  function handleDrop(e) {
    e.preventDefault();
    setIsDragging(false);
    if (disabled) return;
    validateAndSelect(e.dataTransfer.files?.[0]);
  }

  return (
    <div>
      <div
        className={`upload-area ${isDragging ? "upload-area--dragging" : ""} ${previewUrl ? "upload-area--has-preview" : ""}`}
        onClick={() => !disabled && inputRef.current?.click()}
        onDragOver={(e) => {
          e.preventDefault();
          if (!disabled) setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
      >
        {previewUrl ? (
          <img src={previewUrl} alt="업로드한 음식 사진 미리보기" className="upload-area__preview" />
        ) : (
          <p>이미지를 드래그하거나 클릭하여 업로드</p>
        )}
      </div>
      <input
        ref={inputRef}
        type="file"
        accept="image/jpeg,image/png,image/webp"
        hidden
        disabled={disabled}
        onChange={(e) => validateAndSelect(e.target.files?.[0])}
      />
      {error && <p className="error-text">{error}</p>}
    </div>
  );
}

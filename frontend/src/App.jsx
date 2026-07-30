import { useState } from "react";
import "./App.css";
import UploadArea from "./components/UploadArea";
import ResultDashboard from "./components/ResultDashboard";
import { analyzeFood } from "./api";
import logo from "./assets/logo.png";

function App() {
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [status, setStatus] = useState("idle"); // idle | loading | done | error
  const [result, setResult] = useState(null);

  function handleFileSelected(selectedFile) {
    setFile(selectedFile);
    setPreviewUrl(URL.createObjectURL(selectedFile));
    setStatus("idle");
    setResult(null);
  }

  async function handleAnalyze() {
    setStatus("loading");
    try {
      const data = await analyzeFood(file);
      setResult(data);
      setStatus("done");
    } catch {
      setStatus("error");
    }
  }

  function handleReset() {
    setFile(null);
    setPreviewUrl("");
    setStatus("idle");
    setResult(null);
  }

  return (
    <div className="app">
      <header className="app-header">
        <img src={logo} alt="음식 칼로리 분석 대시보드" className="app-header__logo-image" />
      </header>

      {status !== "done" && (
        <>
          <UploadArea
            onFileSelected={handleFileSelected}
            previewUrl={previewUrl}
            disabled={status === "loading"}
          />
          <button className="primary-button" disabled={!file || status === "loading"} onClick={handleAnalyze}>
            {status === "loading" ? "AI가 이미지를 분석 중입니다..." : "분석하기"}
          </button>
          {status === "error" && (
            <p className="error-text">분석 중 오류가 발생했습니다. 다시 시도해주세요.</p>
          )}
        </>
      )}

      {status === "done" && result && (
        <>
          {previewUrl && <img src={previewUrl} alt="분석한 음식 사진" className="result-thumbnail" />}
          <ResultDashboard result={result} />
          <button className="secondary-button" onClick={handleReset}>다른 사진 분석하기</button>
        </>
      )}
    </div>
  );
}

export default App;

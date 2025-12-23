"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";

type UploadItem = {
  doc_id: string;
  filename: string;
};

type Citation = {
  doc_id: string;
  filename: string;
  chunk_id: string;
  snippet: string;
};

type ChatMessage = {
  role: "user" | "assistant";
  content: string;
  citations?: Citation[];
  confidence?: string;
};

const API_BASE = "http://localhost:8000";

export default function Home() {
  const [uploads, setUploads] = useState<UploadItem[]>([]);
  const [status, setStatus] = useState<string>("No documents uploaded yet.");
  const [question, setQuestion] = useState<string>("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [busy, setBusy] = useState(false);

  const handleUpload = async (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    setStatus("Uploading...");
    const res = await fetch(`${API_BASE}/api/upload`, {
      method: "POST",
      body: formData
    });
    if (!res.ok) {
      setStatus("Upload failed.");
      return;
    }
    const data = (await res.json()) as UploadItem;
    setUploads((prev) => [...prev, data]);
    setStatus(`Uploaded ${data.filename}. Ready to index.`);
  };

  const handleIndex = async () => {
    setStatus("Indexing...");
    const res = await fetch(`${API_BASE}/api/index`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({})
    });
    if (!res.ok) {
      setStatus("Indexing failed.");
      return;
    }
    const data = await res.json();
    setStatus(`Indexed ${data.indexed_docs} docs, added ${data.chunks_added} chunks.`);
  };

  const handleReset = async () => {
    setStatus("Clearing storage...");
    const res = await fetch(`${API_BASE}/api/reset`, { method: "POST" });
    if (!res.ok) {
      setStatus("Reset failed.");
      return;
    }
    setUploads([]);
    setMessages([]);
    setStatus("Storage cleared. Upload new documents.");
  };

  const handleAsk = async () => {
    if (!question.trim() || busy) return;
    const q = question.trim();
    setQuestion("");
    setMessages((prev) => [...prev, { role: "user", content: q }]);
    setBusy(true);
    const res = await fetch(`${API_BASE}/api/query`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: q, top_k: 4 })
    });
    setBusy(false);
    if (!res.ok) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Something went wrong. Try again." }
      ]);
      return;
    }
    const data = await res.json();
    setMessages((prev) => [
      ...prev,
      {
        role: "assistant",
        content: data.answer,
        citations: data.citations,
        confidence: data.confidence
      }
    ]);
  };

  return (
    <main className="app">
      <header className="hero">
        <div>
          <p className="eyebrow">PrivateDocQA</p>
          <h1>Private Knowledge Q&A</h1>
          <p className="subtitle">
            Upload local documents, index them on your machine, and ask grounded questions
            with citations.
          </p>
        </div>
        <div className="chip">Local-only RAG MVP</div>
      </header>

      <section className="panel-grid">
        <div className="panel upload-panel">
          <h2>Documents</h2>
          <p className="panel-hint">PDF, TXT, or Markdown files.</p>
          <label className="upload-control">
            <input
              type="file"
              accept=".pdf,.txt,.md"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) handleUpload(file);
              }}
            />
            <span>Choose file</span>
          </label>
          <button className="primary" onClick={handleIndex}>
            Index Documents
          </button>
          <button className="ghost" onClick={handleReset}>
            Reset Storage
          </button>
          <p className="status">{status}</p>
          <div className="list">
            {uploads.length === 0 ? (
              <p className="empty">No uploads yet.</p>
            ) : (
              uploads.map((item) => (
                <div key={item.doc_id} className="list-item">
                  <span>{item.filename}</span>
                  <span className="tag">{item.doc_id.slice(0, 6)}</span>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="panel chat-panel">
          <h2>Ask the library</h2>
          <div className="chat-window">
            {messages.length === 0 ? (
              <div className="empty-chat">
                Ask a question about the documents you indexed. The assistant will only
                answer from those sources.
              </div>
            ) : (
              messages.map((msg, idx) => (
                <div key={idx} className={`bubble ${msg.role}`}>
                  <div className="bubble-text">
                    <ReactMarkdown>{msg.content}</ReactMarkdown>
                  </div>
                  {msg.role === "assistant" && msg.confidence ? (
                    <div className={`confidence ${msg.confidence}`}>
                      {msg.confidence} confidence
                    </div>
                  ) : null}
                  {msg.citations && msg.citations.length > 0 ? (
                    <details className="citations">
                      <summary>Show citations</summary>
                      <ul>
                        {msg.citations.map((c) => (
                          <li key={`${c.doc_id}_${c.chunk_id}`}>
                            <strong>{c.filename}</strong> — {c.chunk_id}
                            <p>{c.snippet}</p>
                          </li>
                        ))}
                      </ul>
                    </details>
                  ) : null}
                  {msg.role === "assistant" && msg.confidence === "low" ? (
                    <div className="tips">
                      Tip: Upload more relevant docs or rephrase your question.
                    </div>
                  ) : null}
                </div>
              ))
            )}
          </div>
          <div className="chat-input">
            <input
              type="text"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask a question grounded in your docs..."
              onKeyDown={(e) => {
                if (e.key === "Enter") handleAsk();
              }}
            />
            <button className="primary" onClick={handleAsk} disabled={busy}>
              {busy ? "Thinking..." : "Ask"}
            </button>
          </div>
        </div>
      </section>
    </main>
  );
}

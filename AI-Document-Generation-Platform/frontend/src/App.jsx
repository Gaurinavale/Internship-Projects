
import { renderAsync } from "docx-preview";
import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./App.css";

const API = "http://127.0.0.1:8000";

function App() {
  const [sessionId, setSessionId] = useState("");
  const [sessions, setSessions] = useState([]);
  const [messages, setMessages] = useState([]);
  const [message, setMessage] = useState("");
  const [selectedFile, setSelectedFile] = useState(null);
  const [downloadFile, setDownloadFile] = useState(null);
  const [sending, setSending] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const [previewOpen, setPreviewOpen] = useState(false);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [previewError, setPreviewError] = useState("");

  const messagesEndRef = useRef(null);
  const fileInputRef = useRef(null);
  const previewContainerRef = useRef(null);

  useEffect(() => {
    initializeChat();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages, sending]);

  useEffect(() => {
    return () => {
      if (downloadFile?.url) {
        window.URL.revokeObjectURL(downloadFile.url);
      }
    };
  }, [downloadFile]);

  useEffect(() => {
    if (!previewOpen || !downloadFile?.blob || !previewContainerRef.current) {
      return;
    }

    let cancelled = false;

    async function showPreview() {
      setPreviewLoading(true);
      setPreviewError("");

      const container = previewContainerRef.current;
      container.innerHTML = "";

      try {
        await renderAsync(
          downloadFile.blob,
          container,
          container,
          {
            className: "docx-preview-page",
            inWrapper: true,
            ignoreWidth: false,
            ignoreHeight: false,
            breakPages: true
          }
        );

        if (cancelled) return;

      } catch (error) {
        console.error("Document preview error:", error);

        if (!cancelled) {
          setPreviewError(
            "Could not display this Word document. You can still download it."
          );
        }
      } finally {
        if (!cancelled) {
          setPreviewLoading(false);
        }
      }
    }

    showPreview();

    return () => {
      cancelled = true;
    };
  }, [previewOpen, downloadFile]);

  async function initializeChat() {
    try {
      const response = await fetch(`${API}/sessions`);
      const data = await response.json();

      if (!response.ok) {
        throw new Error("Could not load chat history");
      }

      const chatSessions = data.sessions || [];
      setSessions(chatSessions);

      const existingSession =
        chatSessions.find(s => s.session_id === "default_session") ||
        chatSessions[0];

      if (existingSession) {
        await openSession(existingSession.session_id);
      } else {
        startNewChat();
      }

    } catch (error) {
      console.error("Session loading error:", error);
      startNewChat();
    }
  }

  async function refreshSessions() {
    try {
      const response = await fetch(`${API}/sessions`);
      const data = await response.json();

      if (response.ok) {
        setSessions(data.sessions || []);
      }
    } catch (error) {
      console.error("Session refresh error:", error);
    }
  }

  function startNewChat() {
    const newId = crypto.randomUUID();

    setSessionId(newId);
    setMessages([]);
    setMessage("");
    setSelectedFile(null);
    setDownloadFile(null);
    setPreviewOpen(false);

    setSessions(prev => [
      {
        session_id: newId,
        title: "New Chat"
      },
      ...prev.filter(s => s.session_id !== newId)
    ]);
  }

  async function openSession(id) {
    try {
      const response = await fetch(
        `${API}/sessions/${encodeURIComponent(id)}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not open chat");
      }

      setSessionId(id);
      setMessages(data.conversation || []);
      setMessage("");
      setSelectedFile(null);
      setDownloadFile(null);
      setPreviewOpen(false);

    } catch (error) {
      alert(error.message);
    }
  }

  function selectDocument(event) {
    const file = event.target.files[0];

    if (!file) return;

    const allowedExtensions = ["docx", "xlsx", "pptx"];
    const extension = file.name.split(".").pop().toLowerCase();

    if (!allowedExtensions.includes(extension)) {
      alert("Please select a DOCX, XLSX or PPTX file.");
      event.target.value = "";
      return;
    }

    setSelectedFile(file);
    setDownloadFile(null);
    setPreviewOpen(false);
    event.target.value = "";
  }

  async function uploadSelectedFile(file) {
    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(
      `${API}/upload?session_id=${encodeURIComponent(sessionId)}`,
      {
        method: "POST",
        body: formData
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "File upload failed");
    }

    return data;
  }

  async function downloadDocument(response, filename) {
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);

    setDownloadFile({
      url,
      blob,
      filename
    });

    setPreviewOpen(false);
  }

  async function editExcel(instruction) {
    const response = await fetch(`${API}/edit/excel`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        session_id: sessionId,
        instruction
      })
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Excel editing failed");
    }

    await downloadDocument(response, "edited_sales_report.xlsx");
  }

  async function editWord(instruction) {
    const response = await fetch(`${API}/edit/word`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        session_id: sessionId,
        instruction
      })
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Word editing failed");
    }

    await downloadDocument(response, "edited_document.docx");
  }

  // PowerPoint editing
  async function editPowerPoint(instruction) {
    const response = await fetch(`${API}/edit/powerpoint`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        session_id: sessionId,
        instruction
      })
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "PowerPoint editing failed");
    }

    await downloadDocument(
      response,
      "edited_presentation.pptx"
    );
  }

  async function copyMessage(text) {
    try {
      await navigator.clipboard.writeText(text);
    } catch (error) {
      console.error("Could not copy message:", error);
    }
  }

  async function sendMessage(event) {
    event.preventDefault();

    if (sending || !sessionId) return;

    if (!message.trim()) {
      if (selectedFile) {
        alert("Please type a question or instruction first.");
      }
      return;
    }

    const question = message.trim();
    const fileToUpload = selectedFile;
    const fileExtension = fileToUpload
      ? fileToUpload.name.split(".").pop().toLowerCase()
      : "";

    setMessages(prev => [
      ...prev,
      {
        role: "user",
        message: question,
        filename: fileToUpload?.name
      }
    ]);

    setMessage("");
    setDownloadFile(null);
    setPreviewOpen(false);
    setSending(true);

    let uploadCompleted = false;

    try {
      if (fileToUpload) {
        setUploading(true);

        await uploadSelectedFile(fileToUpload);

        uploadCompleted = true;
        setSelectedFile(null);

        setMessages(prev => [
          ...prev,
          {
            role: "assistant",
            message: `I've received ${fileToUpload.name}. I'm processing your request now.`
          }
        ]);

        await refreshSessions();
      }

      const lowerMessage = question.toLowerCase();

      // Excel editing detection
      const isExcelEdit =
        /change\s+cell\s+[a-z]+\d+\s+to\s+/i.test(question) ||
        /rename\s+sheet/i.test(question) ||
        /sheet\s+name/i.test(question) ||
        /add\s+row/i.test(question) ||
        /edit\s+excel/i.test(question) ||
        /update\s+excel/i.test(question);

      // Word editing detection
      const isWordEdit =
        lowerMessage.startsWith("replace ") ||
        lowerMessage.startsWith("change heading") ||
        lowerMessage.startsWith("add paragraph") ||
        /^(write|add|insert|create)\s+(the\s+)?(headline|heading|title)/i.test(question);

      // PowerPoint editing detection
      const isPowerPointEdit =
        lowerMessage.startsWith("replace ") ||
        /add\s+slide:/i.test(question) ||
        /add\s+text\s+to\s+slide/i.test(question);

      if (isExcelEdit) {
        if (fileToUpload && fileExtension !== "xlsx") {
          throw new Error("Please attach an Excel (.xlsx) file.");
        }

        setUploading(false);
        await editExcel(question);

        setMessages(prev => [
          ...prev,
          {
            role: "assistant",
            message: "Your Excel file has been updated successfully. You can download the edited file below."
          }
        ]);

      } else if (isWordEdit) {
        if (fileToUpload && fileExtension !== "docx") {
          throw new Error("Please attach a Word (.docx) file.");
        }

        setUploading(false);
        await editWord(question);

        setMessages(prev => [
          ...prev,
          {
            role: "assistant",
            message: "Your Word document has been updated successfully. Preview it before downloading."
          }
        ]);

      } else if (isPowerPointEdit) {
        if (fileToUpload && fileExtension !== "pptx") {
          throw new Error("Please attach a PowerPoint (.pptx) file.");
        }

        setUploading(false);
        await editPowerPoint(question);

        setMessages(prev => [
          ...prev,
          {
            role: "assistant",
            message: "Your PowerPoint presentation has been updated successfully. You can download the edited file below."
          }
        ]);

      } else {
        setUploading(false);

        const response = await fetch(`${API}/chat`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            session_id: sessionId,
            message: question
          })
        });

        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.detail || "Chat request failed");
        }

        setMessages(data.conversation || []);
        await refreshSessions();
      }

    } catch (error) {
      console.error("Message error:", error);

      if (fileToUpload && !uploadCompleted) {
        setSelectedFile(fileToUpload);
      }

      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          message: `I couldn't complete that request. ${error.message}`
        }
      ]);

    } finally {
      setUploading(false);
      setSending(false);
    }
  }

  return (
    <div className="app">

      <aside className={`sidebar ${sidebarOpen ? "" : "closed"}`}>
        <div className="sidebar-header">
          <div className="brand">
            <div className="brand-icon">✦</div>
            <span>Document AI</span>
          </div>

          <button
            className="icon-button"
            onClick={() => setSidebarOpen(false)}
            title="Close sidebar"
          >
            ×
          </button>
        </div>

        <button className="new-chat" onClick={startNewChat}>
          <span>＋</span> New chat
        </button>

        <h3>YOUR CHATS</h3>

        <div className="session-list">
          {sessions.map(session => (
            <button
              key={session.session_id}
              className={`session-item ${
                session.session_id === sessionId ? "active" : ""
              }`}
              onClick={() => openSession(session.session_id)}
            >
              <span className="history-icon">▤</span>
              <span className="session-title">
                {session.title || "New Chat"}
              </span>
            </button>
          ))}
        </div>

        <div className="sidebar-footer">
          <div className="footer-icon">✦</div>
          <div>
            <strong>AI Document Assistant</strong>
            <small>Word · Excel · PowerPoint</small>
          </div>
        </div>
      </aside>

      <main className="main-area">

        <header className="topbar">
          <div className="topbar-left">
            {!sidebarOpen && (
              <button
                className="icon-button"
                onClick={() => setSidebarOpen(true)}
                title="Open sidebar"
              >
                ☰
              </button>
            )}

            <div>
              <h2>AI Document Assistant</h2>
              <span>Ask questions. Edit documents. Get things done.</span>
            </div>
          </div>

          <div className="file-types">
            DOCX <span>·</span> XLSX <span>·</span> PPTX
          </div>
        </header>

        <section className="chat-container">

          {messages.length === 0 ? (
            <div className="welcome">
              <div className="welcome-icon">✦</div>

              <h1>What can I help you with?</h1>

              <p>
                Upload a document, ask questions about it,
                or tell me what you want to change.
              </p>

              <div className="suggestion-list">
                <button onClick={() => setMessage("Summarize my uploaded document.")}>
                  <span>▤</span>
                  <div>
                    <strong>Summarize a document</strong>
                    <small>Understand your file quickly</small>
                  </div>
                </button>

                <button onClick={() => setMessage("What is the content of my uploaded document?")}>
                  <span>⌕</span>
                  <div>
                    <strong>Ask about a document</strong>
                    <small>Find information in your file</small>
                  </div>
                </button>

                <button onClick={() => setMessage("Replace old text with new text")}>
                  <span>✎</span>
                  <div>
                    <strong>Edit a document</strong>
                    <small>Make changes and download the result</small>
                  </div>
                </button>
              </div>
            </div>
          ) : (
            <div className="messages">
              {messages.map((item, index) => (
                <div
                  key={index}
                  className={`message-row ${item.role}`}
                >
                  {item.role === "assistant" && (
                    <div className="assistant-avatar">✦</div>
                  )}

                  <div className="message-content">
                    <div className="message-author">
                      {item.role === "user" ? "You" : "AI Assistant"}
                    </div>

                    <div className="message-bubble">
                      {item.role === "assistant" ? (
                        <ReactMarkdown remarkPlugins={[remarkGfm]}>
                          {item.message || ""}
                        </ReactMarkdown>
                      ) : (
                        item.message
                      )}

                      {item.filename && (
                        <div className="message-attachment">
                          📎 {item.filename}
                        </div>
                      )}
                    </div>

                    {item.role === "assistant" && (
                      <button
                        className="copy-button"
                        onClick={() => copyMessage(item.message)}
                        title="Copy response"
                      >
                        ▢ Copy
                      </button>
                    )}
                  </div>
                </div>
              ))}

              {sending && (
                <div className="message-row assistant">
                  <div className="assistant-avatar">✦</div>
                  <div className="message-content">
                    <div className="message-author">AI Assistant</div>
                    <div className="message-bubble typing-bubble">
                      <span className="typing-dot"></span>
                      <span className="typing-dot"></span>
                      <span className="typing-dot"></span>
                      <span className="typing-text">
                        {uploading
                          ? "Uploading and analyzing your document"
                          : "Thinking"}
                      </span>
                    </div>
                  </div>
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>
          )}

          {selectedFile && (
            <div className="selected-file">
              <div className="file-details">
                <div className="file-preview-icon">📄</div>
                <div>
                  <strong>{selectedFile.name}</strong>
                  <small>
                    {(selectedFile.size / 1024).toFixed(1)} KB · Ready to upload
                  </small>
                </div>
              </div>

              <button
                className="remove-file"
                onClick={() => setSelectedFile(null)}
                disabled={sending}
                title="Remove file"
              >
                ×
              </button>
            </div>
          )}

          {downloadFile && (
            <div className="download-result">
              <div className="download-info">
                <div className="download-file-icon">📄</div>
                <div>
                  <strong>Your document is ready</strong>
                  <small>{downloadFile.filename}</small>
                </div>
              </div>

              <div className="document-actions">
                {downloadFile.filename.toLowerCase().endsWith(".docx") && (
                  <button
                    className="preview-button"
                    onClick={() => setPreviewOpen(true)}
                  >
                    👁 Preview
                  </button>
                )}

                <a
                  href={downloadFile.url}
                  download={downloadFile.filename}
                  className="download-button"
                >
                  ↓ Download
                </a>
              </div>
            </div>
          )}

          {previewOpen && (
            <div
              className="preview-overlay"
              onClick={() => setPreviewOpen(false)}
            >
              <div
                className="preview-modal"
                onClick={event => event.stopPropagation()}
              >
                <div className="preview-header">
                  <div>
                    <strong>Document Preview</strong>
                    <small>{downloadFile?.filename}</small>
                  </div>

                  <button
                    className="preview-close"
                    onClick={() => setPreviewOpen(false)}
                    title="Close preview"
                  >
                    ×
                  </button>
                </div>

                {previewLoading && (
                  <p className="preview-status">
                    Loading document preview...
                  </p>
                )}

                {previewError && (
                  <p className="preview-error">{previewError}</p>
                )}

                <div
                  ref={previewContainerRef}
                  className="word-preview-container"
                />

                <div className="preview-footer">
                  <button
                    className="preview-button"
                    onClick={() => setPreviewOpen(false)}
                  >
                    Close
                  </button>

                  {downloadFile && (
                    <a
                      href={downloadFile.url}
                      download={downloadFile.filename}
                      className="download-button"
                    >
                      ↓ Download
                    </a>
                  )}
                </div>
              </div>
            </div>
          )}

          <div className="input-area">
            <form className="chat-input" onSubmit={sendMessage}>
              <button
                type="button"
                className="attach-button"
                onClick={() => fileInputRef.current?.click()}
                disabled={sending}
                title="Attach a document"
              >
                ＋
              </button>

              <input
                ref={fileInputRef}
                type="file"
                accept=".docx,.pptx,.xlsx"
                onChange={selectDocument}
                hidden
              />

              <input
                type="text"
                placeholder={
                  selectedFile
                    ? "Ask something about this document..."
                    : "Message AI Document Assistant..."
                }
                value={message}
                onChange={e => setMessage(e.target.value)}
                disabled={sending}
              />

              <button
                type="submit"
                className="send-button"
                disabled={sending || !message.trim()}
                title="Send message"
              >
                ↑
              </button>
            </form>

            <p className="input-note">
              AI can make mistakes. Check important document changes before using them.
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;

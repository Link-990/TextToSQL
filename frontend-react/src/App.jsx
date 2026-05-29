/**
 * 主应用组件 - Text2SQL 智能体
 */
import React, { useState, useCallback, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import MessageList from './components/MessageList';
import ChatInput from './components/ChatInput';
import { useSession } from './hooks/useSession';
import { useChatMessages } from './hooks/useChatMessages';
import { sendMessage, healthCheck } from './services/api';
import { Trash2, RefreshCw } from 'lucide-react';

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [backendStatus, setBackendStatus] = useState('checking'); // checking | online | offline

  const {
    sessions,
    currentSessionId,
    isLoadingHistory,
    createSession,
    selectSession,
    updatePreview,
    renameSession,
    deleteSession,
    clearCurrentHistory,
    syncHistoryFromBackend
  } = useSession();

  const {
    messages,
    isLoading,
    isSyncing,
    setIsLoading,
    addUserMessage,
    addAssistantMessage,
    clearMessages,
    syncFromBackend,
    reloadMessages
  } = useChatMessages(currentSessionId);

  // 检查后端状态
  useEffect(() => {
    const checkHealth = async () => {
      try {
        await healthCheck();
        setBackendStatus('online');
      } catch (e) {
        setBackendStatus('offline');
      }
    };

    checkHealth();
    // 每30秒检查一次
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  // 切换会话时同步后端历史
  useEffect(() => {
    if (currentSessionId && backendStatus === 'online') {
      syncFromBackend();
    }
  }, [currentSessionId, backendStatus, syncFromBackend]);

  // 发送消息
  const handleSend = useCallback(async (text) => {
    let sessionId = currentSessionId;

    if (!sessionId) {
      sessionId = createSession();
    }

    if (!sessionId) return;

    addUserMessage(text);
    updatePreview(sessionId, text);

    setIsLoading(true);

    try {
      const result = await sendMessage(text, sessionId);
      addAssistantMessage(
        result.reply,
        result.sql,
        result.raw_sql_result
      );
    } catch (error) {
      addAssistantMessage(
        `请求失败: ${error.message}。请检查网络连接或稍后重试。`,
        null,
        null,
        true
      );
    } finally {
      setIsLoading(false);
    }
  }, [currentSessionId, addUserMessage, addAssistantMessage, setIsLoading, updatePreview, createSession]);

  // 清空当前会话
  const handleClearSession = useCallback(async () => {
    if (!currentSessionId) return;

    if (!window.confirm('确定清空当前会话的所有消息？此操作不可恢复。')) {
      return;
    }

    try {
      await clearCurrentHistory();
      clearMessages();
    } catch (e) {
      alert('清空失败: ' + e.message);
    }
  }, [currentSessionId, clearCurrentHistory, clearMessages]);

  // 选择会话并同步
  const handleSelectSession = useCallback((sessionId) => {
    selectSession(sessionId);
  }, [selectSession]);

  // 删除会话
  const handleDeleteSession = useCallback(async (sessionId) => {
    await deleteSession(sessionId);
  }, [deleteSession]);

  return (
    <div className="app">
      <Sidebar
        sessions={sessions}
        currentSessionId={currentSessionId}
        onSelectSession={handleSelectSession}
        onCreateSession={createSession}
        onRenameSession={renameSession}
        onDeleteSession={handleDeleteSession}
        isOpen={sidebarOpen}
        onToggle={() => setSidebarOpen(!sidebarOpen)}
      />

      <main className="chatMain">
        <header className="chatHeader">
          <div className="headerLeft">
            <h1 className="chatTitle">Text2SQL 智能体</h1>
            <div className="sessionInfo">
              <span className="sessionLabel">当前会话</span>
              <code className="sessionId">
                {currentSessionId ? currentSessionId.substring(0, 8) : '--'}
              </code>
            </div>
          </div>
          <div className="headerRight">
            {/* 后端状态指示器 */}
            <div className={`statusIndicator ${backendStatus}`}>
              <span className="statusDot"></span>
              <span className="statusText">
                {backendStatus === 'checking' && '检测中...'}
                {backendStatus === 'online' && '已连接'}
                {backendStatus === 'offline' && '离线'}
              </span>
            </div>

            {/* 清空当前会话按钮 */}
            {currentSessionId && messages.length > 0 && (
              <button
                className="iconBtn"
                onClick={handleClearSession}
                disabled={isLoading}
                aria-label="清空当前会话"
                title="清空当前会话"
              >
                <Trash2 size={18} />
              </button>
            )}

            {/* 同步按钮 */}
            {backendStatus === 'online' && currentSessionId && (
              <button
                className={`iconBtn ${isSyncing ? 'spinning' : ''}`}
                onClick={syncFromBackend}
                disabled={isSyncing || isLoading}
                aria-label="从后端同步"
                title="从后端同步历史"
              >
                <RefreshCw size={18} />
              </button>
            )}
          </div>
        </header>

        <MessageList
          messages={messages}
          isLoading={isLoading}
        />

        {backendStatus === 'offline' && (
          <div className="offlineBanner">
            后端服务离线，消息将仅保存在本地。请启动后端服务以启用完整功能。
          </div>
        )}

        <ChatInput
          onSend={handleSend}
          disabled={isLoading || backendStatus === 'offline'}
        />
      </main>
    </div>
  );
}

export default App;
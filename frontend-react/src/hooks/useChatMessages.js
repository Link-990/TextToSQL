/**
 * 聊天消息管理 Hook - 支持后端同步
 */
import { useState, useCallback, useEffect } from 'react';
import { getSessionHistory } from '../services/api';

function getMessagesKey(sessionId) {
  return `text2sql_messages_${sessionId}`;
}

export function useChatMessages(sessionId) {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isSyncing, setIsSyncing] = useState(false);

  // 加载会话消息
  useEffect(() => {
    if (!sessionId) {
      setMessages([]);
      return;
    }

    try {
      const stored = localStorage.getItem(getMessagesKey(sessionId));
      setMessages(stored ? JSON.parse(stored) : []);
    } catch (e) {
      console.error('加载消息失败:', e);
      setMessages([]);
    }
  }, [sessionId]);

  // 保存消息
  const saveMessages = useCallback((newMessages) => {
    if (!sessionId) return;

    try {
      localStorage.setItem(getMessagesKey(sessionId), JSON.stringify(newMessages));
    } catch (e) {
      console.error('保存消息失败:', e);
    }
  }, [sessionId]);

  // 添加用户消息
  const addUserMessage = useCallback((content) => {
    const message = {
      id: Date.now().toString(),
      role: 'user',
      content,
      timestamp: new Date().toISOString()
    };

    // 用函数式更新，永远基于最新 state，避免异步场景下的 stale closure
    setMessages(prev => {
      const next = [...prev, message];
      saveMessages(next);
      return next;
    });

    return message;
  }, [saveMessages]);

  // 添加助手消息
  const addAssistantMessage = useCallback((content, sql = null, rawSqlResult = null, isError = false) => {
    const message = {
      id: Date.now().toString(),
      role: 'assistant',
      content,
      sql,
      rawSqlResult,
      isError,
      timestamp: new Date().toISOString()
    };

    // 同上，函数式更新保证能拿到含用户消息的最新 state
    setMessages(prev => {
      const next = [...prev, message];
      saveMessages(next);
      return next;
    });

    return message;
  }, [saveMessages]);

  // 清除消息（本地）
  const clearMessages = useCallback(() => {
    setMessages([]);
    if (sessionId) {
      localStorage.removeItem(getMessagesKey(sessionId));
    }
  }, [sessionId]);

  // 从后端同步历史
  const syncFromBackend = useCallback(async () => {
    if (!sessionId) return;

    try {
      setIsSyncing(true);
      const data = await getSessionHistory(sessionId);

      if (data.messages && data.messages.length > 0) {
        const backendMessages = data.messages.map((msg, index) => ({
          id: `${Date.now()}-${index}`,
          role: msg.role,
          content: msg.content,
          timestamp: msg.timestamp,
          sql: msg.sql,
          rawSqlResult: msg.raw_sql_result
        }));

        // 函数式更新：拿到当前最新 local 消息再合并
        setMessages(prev => {
          const allMsgs = [...prev];
          backendMessages.forEach(bMsg => {
            const exists = prev.some(lMsg =>
              lMsg.content === bMsg.content && lMsg.role === bMsg.role
            );
            if (!exists) allMsgs.push(bMsg);
          });
          allMsgs.sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));
          saveMessages(allMsgs);
          return allMsgs;
        });
      }

      return true;
    } catch (e) {
      console.error('同步失败:', e);
      return false;
    } finally {
      setIsSyncing(false);
    }
  }, [sessionId, saveMessages]);

  // 重新加载消息
  const reloadMessages = useCallback(() => {
    if (!sessionId) {
      setMessages([]);
      return;
    }

    try {
      const stored = localStorage.getItem(getMessagesKey(sessionId));
      setMessages(stored ? JSON.parse(stored) : []);
    } catch (e) {
      console.error('重新加载消息失败:', e);
    }
  }, [sessionId]);

  return {
    messages,
    isLoading,
    isSyncing,
    setIsLoading,
    addUserMessage,
    addAssistantMessage,
    clearMessages,
    syncFromBackend,
    reloadMessages
  };
}
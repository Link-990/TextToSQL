/**
 * 会话管理 Hook - 支持后端同步
 */
import { useState, useCallback, useEffect } from 'react';
import { getSessionHistory, clearSessionHistory } from '../services/api';

const STORAGE_KEY = 'text2sql_sessions';
const CURRENT_KEY = 'text2sql_current_session';

function generateSessionId() {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
    const r = Math.random() * 16 | 0;
    const v = c === 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });
}

export function useSession() {
  const [sessions, setSessions] = useState([]);
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [isLoadingHistory, setIsLoadingHistory] = useState(false);

  // 初始化加载会话
  useEffect(() => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      const loaded = stored ? JSON.parse(stored) : [];
      setSessions(loaded);

      // 恢复上次会话或创建新会话
      const lastSession = localStorage.getItem(CURRENT_KEY);
      if (lastSession && loaded.some(s => s.id === lastSession)) {
        setCurrentSessionId(lastSession);
      } else if (loaded.length > 0) {
        setCurrentSessionId(loaded[0].id);
      }
    } catch (e) {
      console.error('加载会话失败:', e);
      setSessions([]);
    }
  }, []);

  // 保存会话到 localStorage
  const saveSessions = useCallback((newSessions) => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(newSessions));
    } catch (e) {
      console.error('保存会话失败:', e);
    }
  }, []);

  // 创建新会话
  const createSession = useCallback(() => {
    const newSession = {
      id: generateSessionId(),
      createdAt: new Date().toISOString(),
      preview: '新对话',
      name: '新对话'
    };

    const newSessions = [newSession, ...sessions];
    setSessions(newSessions);
    saveSessions(newSessions);
    setCurrentSessionId(newSession.id);
    localStorage.setItem(CURRENT_KEY, newSession.id);

    return newSession.id;
  }, [sessions, saveSessions]);

  // 选择会话 - 同时从后端同步历史
  const selectSession = useCallback(async (sessionId) => {
    setCurrentSessionId(sessionId);
    localStorage.setItem(CURRENT_KEY, sessionId);
  }, []);

  // 更新会话预览；若标题还是默认值则同步用第一条消息自动命名
  const updatePreview = useCallback((sessionId, preview) => {
    const trimmed = preview.trim();
    const short = trimmed.substring(0, 20) + (trimmed.length > 20 ? '...' : '');
    const newSessions = sessions.map(s => {
      if (s.id !== sessionId) return s;
      const isDefaultName = !s.name || s.name === '新对话';
      return {
        ...s,
        preview: short,
        name: isDefaultName ? short : s.name,   // 首条消息自动命名；手动改过的不覆盖
      };
    });
    setSessions(newSessions);
    saveSessions(newSessions);
  }, [sessions, saveSessions]);

  // 重命名会话
  const renameSession = useCallback((sessionId, newName) => {
    const trimmedName = newName.trim();
    if (!trimmedName) return;

    const newSessions = sessions.map(s =>
      s.id === sessionId
        ? { ...s, name: trimmedName.substring(0, 50), preview: trimmedName.substring(0, 30) + (trimmedName.length > 30 ? '...' : '') }
        : s
    );
    setSessions(newSessions);
    saveSessions(newSessions);
  }, [sessions, saveSessions]);

  // 删除会话 - 同时清除后端历史
  const deleteSession = useCallback(async (sessionId) => {
    // 清除后端历史
    try {
      await clearSessionHistory(sessionId);
    } catch (e) {
      console.error('清除后端历史失败:', e);
      // 即使后端失败，也继续删除本地数据
    }

    // 清除本地消息历史
    try {
      localStorage.removeItem(`text2sql_messages_${sessionId}`);
    } catch (e) {
      console.error('清除消息历史失败:', e);
    }

    // 更新会话列表
    const newSessions = sessions.filter(s => s.id !== sessionId);

    // 如果删除的是当前会话，切换到其他会话
    if (sessionId === currentSessionId) {
      const nextSessionId = newSessions.length > 0 ? newSessions[0].id : null;
      setCurrentSessionId(nextSessionId);
      if (nextSessionId) {
        localStorage.setItem(CURRENT_KEY, nextSessionId);
      } else {
        localStorage.removeItem(CURRENT_KEY);
      }
    }

    setSessions(newSessions);
    saveSessions(newSessions);
  }, [sessions, currentSessionId, saveSessions]);

  // 清空当前会话历史 - 同时清除后端
  const clearCurrentHistory = useCallback(async () => {
    if (!currentSessionId) return;

    try {
      await clearSessionHistory(currentSessionId);
      // 清除本地消息
      localStorage.removeItem(`text2sql_messages_${currentSessionId}`);
      return true;
    } catch (e) {
      console.error('清空历史失败:', e);
      throw e;
    }
  }, [currentSessionId]);

  // 从后端同步历史到本地
  const syncHistoryFromBackend = useCallback(async (sessionId) => {
    try {
      setIsLoadingHistory(true);
      const data = await getSessionHistory(sessionId);

      // 将后端历史转换为本地格式并保存
      const messages = data.messages.map(msg => ({
        id: `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
        role: msg.role,
        content: msg.content,
        timestamp: msg.timestamp,
        sql: msg.sql,
        rawSqlResult: msg.raw_sql_result
      }));

      localStorage.setItem(`text2sql_messages_${sessionId}`, JSON.stringify(messages));
      return messages;
    } catch (e) {
      console.error('同步历史失败:', e);
      return null;
    } finally {
      setIsLoadingHistory(false);
    }
  }, []);

  return {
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
  };
}
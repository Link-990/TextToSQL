/**
 * API Service - Text2SQL 智能体
 */

const API_BASE = '/api/v1';

/**
 * 发送聊天消息
 * @param {string} message - 用户消息
 * @param {string} userId - 会话ID
 * @returns {Promise<{reply: string, sql?: string, raw_sql_result?: string}>}
 */
export async function sendMessage(message, userId) {
  const response = await fetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, user_id: userId })
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ error: '请求失败' }));
    throw new Error(error.error || `HTTP ${response.status}`);
  }

  return response.json();
}

/**
 * 获取会话历史
 * @param {string} sessionId - 会话ID
 * @returns {Promise<{session_id: string, messages: Array}>}
 */
export async function getSessionHistory(sessionId) {
  const response = await fetch(`${API_BASE}/sessions/${sessionId}/history`);

  if (!response.ok) {
    throw new Error(`获取历史失败: ${response.status}`);
  }

  return response.json();
}

/**
 * 清除会话历史
 * @param {string} sessionId - 会话ID
 */
export async function clearSessionHistory(sessionId) {
  const response = await fetch(`${API_BASE}/sessions/${sessionId}/history`, {
    method: 'DELETE'
  });

  if (!response.ok) {
    throw new Error(`清除历史失败: ${response.status}`);
  }

  return response.json();
}

/**
 * 健康检查
 */
export async function healthCheck() {
  const response = await fetch(`${API_BASE}/health`);
  return response.json();
}
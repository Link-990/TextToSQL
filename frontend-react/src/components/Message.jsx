/**
 * 单条消息组件
 */
import React from 'react';
import SqlResult from './SqlResult';

function formatTime(timestamp) {
  return new Date(timestamp).toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit'
  });
}

function Message({ message }) {
  const isUser = message.role === 'user';

  return (
    <div className={`message ${isUser ? 'user' : 'assistant'}`}>
      <div className={`messageContent ${message.isError ? 'errorMessage' : ''}`}>
        {message.content}
        {!isUser && (message.sql || message.rawSqlResult) && (
          <SqlResult sql={message.sql} rawResult={message.rawSqlResult} />
        )}
      </div>
      <div className="messageMeta">
        <span className="messageTime">{formatTime(message.timestamp)}</span>
      </div>
    </div>
  );
}

export default Message;
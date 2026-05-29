/**
 * 消息列表组件
 */
import React, { useRef, useEffect } from 'react';
import Message from './Message';
import EmptyState from './EmptyState';
import LoadingIndicator from './LoadingIndicator';

function MessageList({ messages, isLoading }) {
  const containerRef = useRef(null);

  // 自动滚动到底部
  useEffect(() => {
    if (containerRef.current) {
      containerRef.current.scrollTop = containerRef.current.scrollHeight;
    }
  }, [messages, isLoading]);

  if (messages.length === 0 && !isLoading) {
    return (
      <div className="chatMessages">
        <EmptyState />
      </div>
    );
  }

  return (
    <div className="chatMessages" ref={containerRef}>
      {messages.map(msg => (
        <Message key={msg.id} message={msg} />
      ))}
      {isLoading && <LoadingIndicator />}
    </div>
  );
}

export default MessageList;
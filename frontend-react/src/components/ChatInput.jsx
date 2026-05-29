/**
 * 聊天输入组件
 */
import React, { useState, useRef, useCallback } from 'react';
import { Send } from 'lucide-react';

function ChatInput({ onSend, disabled }) {
  const [text, setText] = useState('');
  const textareaRef = useRef(null);

  // 自动调整高度
  const adjustHeight = useCallback(() => {
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = 'auto';
      textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
    }
  }, []);

  const handleInput = (e) => {
    setText(e.target.value);
    adjustHeight();
  };

  const handleSend = () => {
    if (text.trim() && !disabled) {
      onSend(text.trim());
      setText('');
      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto';
      }
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="inputArea">
      <div className="inputWrapper">
        <textarea
          ref={textareaRef}
          value={text}
          onChange={handleInput}
          onKeyDown={handleKeyDown}
          placeholder="输入你的问题..."
          rows={1}
          disabled={disabled}
        />
        <button
          className="sendBtn"
          onClick={handleSend}
          disabled={disabled || !text.trim()}
          aria-label="发送"
        >
          <Send size={20} />
        </button>
      </div>
      <p className="inputHint">按 Enter 发送，Shift+Enter 换行</p>
    </div>
  );
}

export default ChatInput;
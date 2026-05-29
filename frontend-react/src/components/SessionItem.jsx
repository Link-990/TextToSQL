/**
 * 单个会话项组件 - 支持重命名和删除
 */
import React, { useState, useRef, useEffect } from 'react';
import { Edit2, Trash2, Check, X } from 'lucide-react';

function SessionItem({
  session,
  isActive,
  onSelect,
  onRename,
  onDelete,
  onCloseSidebar
}) {
  const [isEditing, setIsEditing] = useState(false);
  const [editName, setEditName] = useState(session.name || session.preview);
  const inputRef = useRef(null);

  // 编辑模式下自动聚焦
  useEffect(() => {
    if (isEditing && inputRef.current) {
      inputRef.current.focus();
      inputRef.current.select();
    }
  }, [isEditing]);

  // 开始编辑
  const handleStartEdit = (e) => {
    e.stopPropagation();
    setEditName(session.name || session.preview);
    setIsEditing(true);
  };

  // 确认编辑
  const handleConfirmEdit = (e) => {
    e.stopPropagation();
    if (editName.trim()) {
      onRename(session.id, editName.trim());
    }
    setIsEditing(false);
  };

  // 取消编辑
  const handleCancelEdit = (e) => {
    e.stopPropagation();
    setIsEditing(false);
  };

  // 删除会话
  const handleDelete = (e) => {
    e.stopPropagation();
    if (window.confirm(`确定删除会话 "${session.name || session.preview}"？\n该会话的所有消息历史将被清除。`)) {
      onDelete(session.id);
    }
  };

  // 选择会话
  const handleSelect = () => {
    if (!isEditing) {
      onSelect(session.id);
      if (window.innerWidth <= 768) {
        onCloseSidebar();
      }
    }
  };

  // 键盘事件处理
  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      handleConfirmEdit(e);
    } else if (e.key === 'Escape') {
      handleCancelEdit(e);
    }
  };

  if (isEditing) {
    return (
      <div className="sessionItem editing">
        <input
          ref={inputRef}
          type="text"
          value={editName}
          onChange={(e) => setEditName(e.target.value)}
          onKeyDown={handleKeyDown}
          onClick={(e) => e.stopPropagation()}
          className="sessionEditInput"
          maxLength={50}
        />
        <div className="sessionEditActions">
          <button
            className="iconBtn small"
            onClick={handleConfirmEdit}
            aria-label="确认"
          >
            <Check size={14} />
          </button>
          <button
            className="iconBtn small"
            onClick={handleCancelEdit}
            aria-label="取消"
          >
            <X size={14} />
          </button>
        </div>
      </div>
    );
  }

  return (
    <div
      className={`sessionItem ${isActive ? 'active' : ''}`}
      onClick={handleSelect}
    >
      <span className="sessionName">{session.name || session.preview}</span>
      <div className="sessionActions">
        <button
          className="iconBtn small"
          onClick={handleStartEdit}
          aria-label="重命名"
        >
          <Edit2 size={14} />
        </button>
        <button
          className="iconBtn small danger"
          onClick={handleDelete}
          aria-label="删除"
        >
          <Trash2 size={14} />
        </button>
      </div>
    </div>
  );
}

export default SessionItem;
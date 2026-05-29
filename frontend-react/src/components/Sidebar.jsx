/**
 * 侧边栏组件 - 会话管理
 */
import React from 'react';
import { Plus, Menu, PanelLeftClose, PanelLeftOpen } from 'lucide-react';
import SessionItem from './SessionItem';

function Sidebar({
  sessions,
  currentSessionId,
  onSelectSession,
  onCreateSession,
  onRenameSession,
  onDeleteSession,
  isOpen,
  onToggle
}) {
  return (
    <>
      {/* 移动端切换按钮（仅小屏显示） */}
      <button
        className="sidebarToggle"
        onClick={onToggle}
        aria-label="切换侧边栏"
      >
        <Menu size={24} />
      </button>

      {/* 侧边栏（桌面 + 移动共用） */}
      <aside className={`sidebar ${isOpen ? 'open' : 'collapsed'}`}>
        {/* 收起状态：只显示展开按钮 */}
        {!isOpen && (
          <div className="sidebarCollapsedBar">
            <button
              className="iconBtn"
              onClick={onToggle}
              aria-label="展开侧边栏"
              title="展开侧边栏"
            >
              <PanelLeftOpen size={20} />
            </button>
          </div>
        )}

        {/* 展开状态：完整内容 */}
        {isOpen && (
          <>
            <div className="sidebarHeader">
              <h2 className="sidebarTitle">会话管理</h2>
              <div style={{ display: 'flex', gap: '4px' }}>
                <button
                  className="iconBtn"
                  onClick={onCreateSession}
                  aria-label="创建新会话"
                  title="创建新会话"
                >
                  <Plus size={20} />
                </button>
                <button
                  className="iconBtn"
                  onClick={onToggle}
                  aria-label="收起侧边栏"
                  title="收起侧边栏"
                >
                  <PanelLeftClose size={20} />
                </button>
              </div>
            </div>

            <div className="sessionList">
              {sessions.length === 0 ? (
                <div className="sessionEmpty">暂无会话，点击 + 创建</div>
              ) : (
                sessions.map(session => (
                  <SessionItem
                    key={session.id}
                    session={session}
                    isActive={session.id === currentSessionId}
                    onSelect={onSelectSession}
                    onRename={onRenameSession}
                    onDelete={onDeleteSession}
                    onCloseSidebar={() => onToggle(false)}
                  />
                ))
              )}
            </div>
          </>
        )}
      </aside>
    </>
  );
}

export default Sidebar;
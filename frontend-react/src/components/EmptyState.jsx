/**
 * 空状态组件
 */
import React from 'react';
import { MessageSquare } from 'lucide-react';

function EmptyState() {
  return (
    <div className="emptyState">
      <div className="emptyIcon">
        <MessageSquare size={48} strokeWidth={1.5} />
      </div>
      <p className="emptyText">开始提问，让智能体帮你查询数据</p>
      <p className="emptyHint">例如："销量最高的三本书是什么？"</p>
    </div>
  );
}

export default EmptyState;
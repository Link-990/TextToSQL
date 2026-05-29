/**
 * SQL 结果展示组件
 */
import React, { useState } from 'react';
import { ChevronDown } from 'lucide-react';

function SqlResult({ sql, rawResult }) {
  const [isExpanded, setIsExpanded] = useState(true);

  if (!sql && !rawResult) return null;

  return (
    <div className="sqlResult">
      <div className="sqlResultHeader">
        <span className="sqlResultTitle">SQL 查询结果</span>
        <button
          className="sqlResultToggle"
          onClick={() => setIsExpanded(!isExpanded)}
          aria-label={isExpanded ? '收起' : '展开'}
        >
          <ChevronDown
            size={16}
            style={{
              transform: isExpanded ? 'rotate(0deg)' : 'rotate(-90deg)',
              transition: 'transform var(--duration-fast) var(--ease-out)'
            }}
          />
        </button>
      </div>
      <div className={`sqlResultBody ${isExpanded ? '' : 'collapsed'}`}>
        {sql && (
          <div className="sqlCode">{sql}</div>
        )}
        {rawResult && (
          <pre>{rawResult}</pre>
        )}
      </div>
    </div>
  );
}

export default SqlResult;
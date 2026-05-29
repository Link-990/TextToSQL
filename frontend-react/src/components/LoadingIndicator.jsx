/**
 * 加载指示器组件
 */
import React from 'react';

function LoadingIndicator() {
  return (
    <div className="loading">
      <div className="loadingDots">
        <span className="loadingDot" />
        <span className="loadingDot" />
        <span className="loadingDot" />
      </div>
      <span>正在思考...</span>
    </div>
  );
}

export default LoadingIndicator;
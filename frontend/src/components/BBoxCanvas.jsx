import React, { useRef, useEffect } from 'react';

export const BBoxCanvas = ({ imageUrl, boundingBoxes = [] }) => {
  const canvasRef = useRef(null);

  useEffect(() => {
    if (!imageUrl || !canvasRef.current) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    const img = new Image();
    img.src = imageUrl;

    img.onload = () => {
      // Calculate responsive dimensions maintaining aspect ratio
      const maxWidth = 560;
      const scale = Math.min(1, maxWidth / img.naturalWidth);
      const displayWidth = img.naturalWidth * scale;
      const displayHeight = img.naturalHeight * scale;

      canvas.width = displayWidth;
      canvas.height = displayHeight;

      // Draw base image
      ctx.drawImage(img, 0, 0, displayWidth, displayHeight);

      // Draw YOLO bounding boxes
      const scaleX = displayWidth / img.naturalWidth;
      const scaleY = displayHeight / img.naturalHeight;

      boundingBoxes.forEach((box, idx) => {
        const x = box.x1 * scaleX;
        const y = box.y1 * scaleY;
        const width = (box.x2 - box.x1) * scaleX;
        const height = (box.y2 - box.y1) * scaleY;

        // Bounding box border
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 2.5;
        ctx.strokeRect(x, y, width, height);

        // Semi-transparent lesion overlay
        ctx.fillStyle = 'rgba(239, 68, 68, 0.15)';
        ctx.fillRect(x, y, width, height);

        // Label pill background
        const labelText = `${box.label || 'Lesion'} (${(box.confidence * 100).toFixed(0)}%)`;
        ctx.font = 'bold 11px Plus Jakarta Sans, sans-serif';
        const textWidth = ctx.measureText(labelText).width;
        
        ctx.fillStyle = '#ef4444';
        ctx.fillRect(x, Math.max(0, y - 20), textWidth + 10, 20);

        // Label text
        ctx.fillStyle = '#ffffff';
        ctx.fillText(labelText, x + 5, Math.max(14, y - 5));
      });
    };
  }, [imageUrl, boundingBoxes]);

  if (!imageUrl) return null;

  return (
    <div style={{ position: 'relative', display: 'inline-block', borderRadius: '0.75rem', overflow: 'hidden', border: '1px solid var(--surface-border)' }}>
      <canvas ref={canvasRef} style={{ display: 'block', maxWidth: '100%', height: 'auto' }} />
    </div>
  );
};

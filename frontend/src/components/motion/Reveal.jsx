import React from "react";
import { LazyMotion, domAnimation, m, useReducedMotion } from "framer-motion";

export function MotionProvider({ children }) {
  return <LazyMotion features={domAnimation} strict>{children}</LazyMotion>;
}

export function Reveal({ children, delay = 0, y = 28, as = "div", className, style }) {
  const reduce = useReducedMotion();
  const Tag = m[as] || m.div;
  return (
    <Tag
      className={className}
      style={style}
      initial={reduce ? false : { opacity: 0, y }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-80px" }}
      transition={{ duration: 0.8, delay, ease: [0.16, 1, 0.3, 1] }}
    >
      {children}
    </Tag>
  );
}

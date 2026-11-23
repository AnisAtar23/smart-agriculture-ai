import React from 'react';
import { MotionProvider } from '../../components/motion/Reveal';

import { HeroSection } from './sections/HeroSection';
import { QuickActionsSection } from './sections/QuickActionsSection';
import { LiveStripSection } from './sections/LiveStripSection';
import { HowItWorksSection } from './sections/HowItWorksSection';
import { FeatureBentoSection } from './sections/FeatureBentoSection';
import { CoverageMarqueeSection } from './sections/CoverageMarqueeSection';
import { ChooseYourWaySection } from './sections/ChooseYourWaySection';
import { SafetyPromiseSection } from './sections/SafetyPromiseSection';
import { TryItNowSection } from './sections/TryItNowSection';
import { SeasonalTipsSection } from './sections/SeasonalTipsSection';
import { FaqSection } from './sections/FaqSection';
import { FinalCtaSection } from './sections/FinalCtaSection';

export const HomePage = () => {
  return (
    <MotionProvider>
      <main
        id="home-main-content"
        className="home-redesign"
        style={{
          width: '100%',
          minHeight: '100dvh',
          backgroundColor: '#ffffff',
          color: 'var(--text-primary, #111827)',
          overflowX: 'hidden',
        }}
      >
        {/* 1. Hero */}
        <HeroSection />

        {/* 2. Quick actions */}
        <QuickActionsSection />

        {/* 3. Live strip */}
        <LiveStripSection />

        {/* 4. How it works */}
        <HowItWorksSection />

        {/* 5. Feature bento grid */}
        <FeatureBentoSection />

        {/* 6. Crops we cover */}
        <CoverageMarqueeSection />

        {/* 7. Choose your way */}
        <ChooseYourWaySection />

        {/* 8. Safety promise */}
        <SafetyPromiseSection />

        {/* 9. Try it now */}
        <TryItNowSection />

        {/* 10. Seasonal tips */}
        <SeasonalTipsSection />

        {/* 11. FAQ */}
        <FaqSection />

        {/* 12. Final call-to-action */}
        <FinalCtaSection />
      </main>
    </MotionProvider>
  );
};

export default HomePage;

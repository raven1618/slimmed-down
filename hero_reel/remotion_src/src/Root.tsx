import React from "react";
import { Composition } from "remotion";
import { OrizonIntro } from "./OrizonIntro";
export const Root: React.FC = () => (
  <Composition id="OrizonIntro" component={OrizonIntro} durationInFrames={300} fps={30} width={1080} height={1920} />
);

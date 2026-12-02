# Core Idea: The Reversal

## The Problem
Metro authorities rely on CCTV, manual inspections, and passenger complaints to know what's happening inside trains. This is reactive, expensive, and lacks emotional/experiential context (e.g., "Is it too loud in Coach 3?").

## The Reversal
Every other hackathon team is building an app to *help the passenger*. We are building an app to *help the train*. 

## The Solution
The Ghost Conductor turns every passenger's phone into a passive, multimodal IoT sensor. 
1. It listens to wheel friction, ambient crowd noise, and PA announcements.
2. It periodically checks camera frames for crowd density and visual anomalies.
3. It translates this into structured operational data for the Metro.

## Why Gemini?
Gemini 1.5's massive context window and native multimodal capabilities allow us to send a 30-second audio clip + an image at the same time, and ask it to reason about the *relationship* between them (e.g., "The crowd is dense, but the PA announcement volume is low").
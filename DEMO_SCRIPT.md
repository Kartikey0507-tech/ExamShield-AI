
**DEMO_SCRIPT.md**

```md
# ExamShield AI Demo Script

## 1. Introduction

Hello, my project is ExamShield AI, an AI-powered exam paper leak detection and safe paper switching system.

The problem I am solving is exam paper leaks. When a paper is leaked, the entire exam is usually cancelled, which affects honest students, institutions, and public trust.

ExamShield AI reduces this risk by detecting leaked paper sets early and switching all exam centers to the same safe non-leaked paper.

## 2. Core Idea

Instead of depending on only one question paper, the system stores multiple pre-approved paper sets for the same exam.

If one paper set is leaked, the AI identifies which set is compromised, blocks it, and selects another safe paper set for all exam centers.

The important point is that all students still receive the same paper. The system does not give different papers to different students.

## 3. Admin Dashboard Demo

First, I open the Admin Dashboard.

Here we can see total paper sets, safe paper sets, blocked paper sets, selected paper set, paper status overview, and recent activity logs.

I can reset demo data, clear activity logs, add new paper sets, and configure a scheduled paper release time.

## 4. Scheduled Release Demo

The system supports time-locked paper access.

I set a paper release date and time from the Admin Dashboard. Before this time, exam centers cannot view the final paper. After the release time, the selected safe paper becomes visible in the Exam Center Portal.

This reduces the risk of early paper exposure.

## 5. Online Leak Monitor Demo

Next, I open the Online Leak Monitor.

This page simulates public online platform monitoring. In a real system, this can be connected to approved public sources or official APIs.

I add a suspicious online post containing leaked questions, then click Scan Online Platforms.

The AI compares the online post with all stored paper sets using text similarity.

The system detects the leaked paper, shows the confidence score, counts exact and partial question matches, and classifies the risk as LOW, MEDIUM, or HIGH.

## 6. Automatic Action

After detection, the leaked paper set is automatically blocked.

Then the system selects another safe paper set for all exam centers.

This helps reduce the chance of cancelling the exam while keeping the exam fair.

## 7. OCR Demo

The system also supports OCR.

If the leaked paper is shared as an image or screenshot, I can upload the image in the Manual Leak Detection page.

OCR extracts text from the image, and the AI checks which paper set it matches.

## 8. Watermark Tracking

Every exam center has a unique watermark code.

If leaked content contains a watermark, the system can identify the possible source center.

For example, if the leaked content contains WM-DELHI-002, the system identifies Delhi Exam Center as the possible source.

## 9. Exam Center Portal

Finally, I open the Exam Center Portal.

Here each exam center can access only the final selected safe paper. If the scheduled release time has not arrived, the paper remains locked.

All centers receive the same selected non-leaked paper, which keeps the exam fair.

## 10. Conclusion

ExamShield AI does not only try to prevent leaks. It also reduces the damage caused by leaks.

Even if one or two paper sets are leaked, the system can block the leaked set, select a safe paper, and allow the exam to continue fairly.

This protects students, reduces cancellations, and improves trust in the examination system.
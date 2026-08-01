# Research Paper Assets

This folder contains all publication-ready figures, tables, and flowcharts for the Behavioral Analysis research paper.

## 📊 Contents

### **Figures (6 total)**

1. **figure1_accuracy_comparison.png**
   - Model accuracy comparison across all components
   - Shows FER emotion detection (70%) and audio analysis metrics (80-85%)
   - Bar chart with color-coded components

2. **figure2_confusion_matrix.png**
   - Confusion matrix for FER emotion recognition model
   - 7 emotion classes: Happy, Sad, Angry, Neutral, Fear, Surprise, Disgust
   - Heatmap visualization showing prediction accuracy

3. **figure3_emotion_distribution.png**
   - Dual visualization: pie chart + bar chart
   - Shows emotion distribution in test dataset
   - Frequency analysis of each emotion category

4. **figure4_audio_metrics.png**
   - Comprehensive audio analysis visualization (4 subplots)
   - Jitter distribution (voice stability)
   - Shimmer distribution (amplitude variation)
   - Pause duration analysis
   - Overall audio feature accuracy

5. **figure5_confidence_distribution.png**
   - Confidence score analysis (4 subplots)
   - Overall distribution histogram
   - Box plot by category (High/Medium/Low)
   - Cumulative distribution function
   - Category breakdown pie chart

6. **figure6_performance_metrics.png**
   - System performance analysis (4 subplots)
   - Processing time vs video length
   - Frame rate impact on accuracy/speed
   - Speed vs accuracy trade-off
   - System resource utilization

### **Table**

- **table1_model_specifications.csv** (CSV format)
- **table1_model_specifications.png** (Image format)

  Comprehensive specifications including:
  - Component names and methods
  - Accuracy percentages
  - Dataset/sample sizes
  - Processing times
  - Key parameters

### **Flowchart**

- **flowchart_system_architecture.png**
  - Complete behavioral analysis pipeline
  - Visual analysis path (left): Frame extraction → Face detection → Emotion recognition
  - Audio analysis path (right): Audio extraction → Jitter/Shimmer/Pause analysis
  - Integration and final output stages
  - Color-coded by operation type (Input/Process/Decision/Output)

## 📐 Specifications

- **Resolution**: 300 DPI (publication quality)
- **Format**: PNG (lossless compression)
- **Style**: Professional serif fonts, consistent color scheme
- **Size**: Optimized for research paper inclusion

## 🎯 Usage in Research Paper

All assets are ready for direct inclusion in your research paper:

```latex
\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.8\textwidth]{research_paper_assets/figure1_accuracy_comparison.png}
  \caption{Model accuracy comparison across emotion detection and audio analysis components.}
  \label{fig:accuracy}
\end{figure}
```

## 📝 Key Metrics Summary

- **FER Emotion Recognition**: 70% accuracy (20 test samples)
- **Jitter Analysis**: 85% accuracy
- **Shimmer Analysis**: 83% accuracy
- **Pause Detection**: 80% accuracy
- **Overall Audio Model**: 82.5% accuracy
- **System Average**: 76.3% accuracy

## 🔄 Regenerating Assets

To regenerate all assets:

```bash
python generate_research_assets.py
```

All files will be recreated in this folder with the latest data.

---

**Generated on**: 2026-01-22  
**For**: Behavioral Analysis API Research Paper  
**Version**: 1.0

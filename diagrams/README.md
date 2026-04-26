# System Architecture Diagrams

This folder contains all Mermaid diagrams for the Norwegian Educational Regulations RAG System.

## 📊 Diagrams Available

### **Figure 1: Complete System Architecture**
- **File**: `figure1-complete-architecture.mmd`
- **Type**: Component diagram
- **Shows**: All components (Frontend, Backend, Azure, Database) with connections
- **Use for**: Complete technical architecture overview

### **Figure 2: RAG Query Flow**
- **File**: `figure2-rag-query-flow.mmd`
- **Type**: Sequence diagram
- **Shows**: Step-by-step RAG query processing
- **Use for**: Explaining how RAG works

### **Figure 3: Document Indexing Flow**
- **File**: `figure3-document-indexing.mmd`
- **Type**: Sequence diagram
- **Shows**: 3-phase document upload and indexing process
- **Use for**: Explaining document preparation

### **Figure 4: System Overview**
- **File**: `figure4-system-overview.mmd`
- **Type**: Flow diagram
- **Shows**: 3 main flows (Query, Upload, Index)
- **Use for**: High-level system overview

---

## 🎨 How to Render These Diagrams

### **Option 1: Online Mermaid Editor (Easiest)**
1. Go to: https://mermaid.live/
2. Copy the content from any `.mmd` file
3. Paste into the editor
4. Download as PNG/SVG

### **Option 2: VS Code Extension**
1. Install "Markdown Preview Mermaid Support" extension
2. Create a markdown file with:
   ````markdown
   ```mermaid
   [paste diagram code here]
   ```
   ````
3. Preview and export

### **Option 3: Command Line (mermaid-cli)**
```bash
# Install
npm install -g @mermaid-js/mermaid-cli

# Render
mmdc -i figure1-complete-architecture.mmd -o figure1.png
mmdc -i figure2-rag-query-flow.mmd -o figure2.png
mmdc -i figure3-document-indexing.mmd -o figure3.png
mmdc -i figure4-system-overview.mmd -o figure4.png
```

---

## 📝 For Your University Essay

**Recommended Usage:**

1. **Introduction**: Use Figure 4 (System Overview)
2. **Architecture Section**: Use Figure 1 (Complete Architecture)
3. **RAG Implementation**: Use Figure 2 (Query Flow)
4. **Document Processing**: Use Figure 3 (Indexing Flow)

**Caption Examples:**
- "Figure 1: Complete system architecture showing frontend, backend, and Azure cloud services"
- "Figure 2: RAG query processing flow with citation validation"
- "Figure 3: Document upload and indexing pipeline with intelligent chunking"
- "Figure 4: System overview showing three main operational flows"

---

**Created for Norwegian Educational Regulations RAG System** 🎓🇳🇴


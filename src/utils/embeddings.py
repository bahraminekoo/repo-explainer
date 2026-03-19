import os
import pickle
from typing import List, Dict, Any, Optional
import faiss
import numpy as np
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document


class EmbeddingManager:
    def __init__(self, llm_provider, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.llm_provider = llm_provider
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
        )
        self.vector_store = None
    
    def create_documents(self, files: List[Dict[str, Any]]) -> List[Document]:
        documents = []
        
        for file in files:
            content = file.get('content', '')
            if not content:
                continue
            
            metadata = {
                'path': file['path'],
                'language': file.get('language', 'Unknown'),
                'extension': file.get('extension', ''),
            }
            
            chunks = self.text_splitter.split_text(content)
            
            for i, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={
                        **metadata,
                        'chunk_index': i,
                        'total_chunks': len(chunks),
                    }
                )
                documents.append(doc)
        
        return documents
    
    def build_index(self, files: List[Dict[str, Any]]) -> FAISS:
        documents = self.create_documents(files)
        
        if not documents:
            raise ValueError("No documents to index")
        
        embeddings = self.llm_provider.get_embeddings()
        self.vector_store = FAISS.from_documents(documents, embeddings)
        
        return self.vector_store
    
    def save_index(self, index_path: str):
        if self.vector_store is None:
            raise ValueError("No vector store to save")
        
        os.makedirs(os.path.dirname(index_path), exist_ok=True)
        self.vector_store.save_local(index_path)
    
    def load_index(self, index_path: str):
        embeddings = self.llm_provider.get_embeddings()
        self.vector_store = FAISS.load_local(
            index_path, 
            embeddings,
            allow_dangerous_deserialization=True
        )
        return self.vector_store
    
    def search(self, query: str, k: int = 5) -> List[Document]:
        if self.vector_store is None:
            raise ValueError("No vector store available")
        
        results = self.vector_store.similarity_search(query, k=k)
        return results
    
    def search_with_scores(self, query: str, k: int = 5) -> List[tuple]:
        if self.vector_store is None:
            raise ValueError("No vector store available")
        
        results = self.vector_store.similarity_search_with_score(query, k=k)
        return results
    
    def get_relevant_context(self, query: str, k: int = 10) -> str:
        results = self.search(query, k=k)
        
        context_parts = []
        seen_files = set()
        
        for doc in results:
            file_path = doc.metadata.get('path', 'unknown')
            
            if file_path not in seen_files:
                context_parts.append(f"File: {file_path}")
                seen_files.add(file_path)
            
            context_parts.append(doc.page_content)
            context_parts.append("---")
        
        return "\n".join(context_parts)

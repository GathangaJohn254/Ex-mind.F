import React, { useState, useEffect } from 'react'
import { BookOpen, Clock, User, Calendar, Heart, Share2, Bookmark, ChevronLeft, ChevronRight } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import { formatDate } from '../../utils/helpers'
import Button from '../common/Button'

const ArticleViewer = ({ article, onNext, onPrevious, onComplete, onBookmark }) => {
  const [readingProgress, setReadingProgress] = useState(0)
  const [isBookmarked, setIsBookmarked] = useState(false)

  useEffect(() => {
    const handleScroll = () => {
      const element = document.getElementById('article-content')
      if (element) {
        const scrollTop = element.scrollTop
        const scrollHeight = element.scrollHeight - element.clientHeight
        const progress = (scrollTop / scrollHeight) * 100
        setReadingProgress(progress)
        
        // Mark as complete when 90% read
        if (progress >= 90 && !article.completed) {
          onComplete?.()
        }
      }
    }

    const articleElement = document.getElementById('article-content')
    articleElement?.addEventListener('scroll', handleScroll)
    return () => articleElement?.removeEventListener('scroll', handleScroll)
  }, [article, onComplete])

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="border-b border-gray-200 pb-4 mb-6">
        <h1 className="text-2xl md:text-3xl font-bold text-gray-900 mb-3">{article.title}</h1>
        <div className="flex flex-wrap items-center gap-4 text-sm text-gray-500">
          <div className="flex items-center">
            <User className="h-4 w-4 mr-1" />
            {article.author}
          </div>
          <div className="flex items-center">
            <Calendar className="h-4 w-4 mr-1" />
            {formatDate(article.created_at)}
          </div>
          <div className="flex items-center">
            <Clock className="h-4 w-4 mr-1" />
            {article.read_time || `${Math.ceil(article.content?.length / 1000)} min read`}
          </div>
          <div className="flex items-center">
            <BookOpen className="h-4 w-4 mr-1" />
            {article.category}
          </div>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="sticky top-0 z-10 bg-white h-1">
        <div
          className="h-full bg-primary-600 transition-all duration-300"
          style={{ width: `${readingProgress}%` }}
        />
      </div>

      {/* Content */}
      <div
        id="article-content"
        className="flex-1 overflow-y-auto py-4 prose prose-sm md:prose-base max-w-none"
        style={{ maxHeight: 'calc(100vh - 300px)' }}
      >
        <ReactMarkdown>{article.content}</ReactMarkdown>
      </div>

      {/* Footer Actions */}
      <div className="border-t border-gray-200 pt-4 mt-4 flex items-center justify-between">
        <div className="flex space-x-2">
          <button
            onClick={() => onBookmark?.(article.id)}
            className={`p-2 rounded-lg transition-colors ${
              isBookmarked
                ? 'text-primary-600 bg-primary-50'
                : 'text-gray-400 hover:text-primary-600 hover:bg-gray-100'
            }`}
          >
            <Bookmark className="h-5 w-5" />
          </button>
          <button
            onClick={() => {/* Share functionality */}}
            className="p-2 text-gray-400 hover:text-primary-600 rounded-lg hover:bg-gray-100"
          >
            <Share2 className="h-5 w-5" />
          </button>
          <button
            onClick={() => {/* Like functionality */}}
            className="p-2 text-gray-400 hover:text-red-500 rounded-lg hover:bg-gray-100"
          >
            <Heart className="h-5 w-5" />
          </button>
        </div>
        <div className="flex space-x-2">
          {onPrevious && (
            <Button variant="outline" onClick={onPrevious}>
              <ChevronLeft className="h-4 w-4 mr-1" />
              Previous
            </Button>
          )}
          {onNext && (
            <Button onClick={onNext}>
              Next
              <ChevronRight className="h-4 w-4 ml-1" />
            </Button>
          )}
        </div>
      </div>
    </div>
  )
}

export default ArticleViewer
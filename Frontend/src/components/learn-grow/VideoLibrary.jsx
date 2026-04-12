import React, { useState } from 'react'
import { Play, Clock, Heart, Share2, Bookmark, X, Maximize2, Volume2, VolumeX } from 'lucide-react'
import ReactPlayer from 'react-player'
import { formatDate } from '../../utils/helpers'
import Button from '../common/Button'

const VideoLibrary = ({ videos }) => {
  const [selectedVideo, setSelectedVideo] = useState(null)
  const [isPlaying, setIsPlaying] = useState(false)
  const [isMuted, setIsMuted] = useState(false)
  const [progress, setProgress] = useState(0)

  const getCategoryColor = (category) => {
    const colors = {
      anxiety: 'bg-blue-100 text-blue-800',
      depression: 'bg-purple-100 text-purple-800',
      stress: 'bg-orange-100 text-orange-800',
      mindfulness: 'bg-green-100 text-green-800',
    }
    return colors[category] || 'bg-gray-100 text-gray-800'
  }

  if (!videos?.length) {
    return (
      <div className="text-center py-12">
        <Play className="h-12 w-12 text-gray-300 mx-auto mb-3" />
        <p className="text-gray-500">No videos available</p>
      </div>
    )
  }

  return (
    <>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {videos.map(video => (
          <div
            key={video.resource_id}
            className="bg-white rounded-xl overflow-hidden shadow-sm border border-gray-100 hover:shadow-md transition-all cursor-pointer"
            onClick={() => setSelectedVideo(video)}
          >
            <div className="relative aspect-video bg-gray-900 flex items-center justify-center">
              <Play className="h-12 w-12 text-white opacity-80 hover:opacity-100 transition-opacity" />
              {video.thumbnail_url && (
                <img src={video.thumbnail_url} alt={video.title} className="absolute inset-0 w-full h-full object-cover" />
              )}
            </div>
            <div className="p-4">
              <div className="flex items-start justify-between mb-2">
                <h3 className="font-semibold text-gray-900 line-clamp-1">{video.title}</h3>
                <button
                  onClick={(e) => { e.stopPropagation(); /* Bookmark logic */ }}
                  className="text-gray-400 hover:text-primary-600"
                >
                  <Bookmark className="h-4 w-4" />
                </button>
              </div>
              <p className="text-sm text-gray-600 line-clamp-2 mb-3">{video.description}</p>
              <div className="flex items-center justify-between">
                <span className={`px-2 py-1 text-xs rounded-full ${getCategoryColor(video.category)}`}>
                  {video.category}
                </span>
                <div className="flex items-center space-x-2 text-xs text-gray-500">
                  <Clock className="h-3 w-3" />
                  <span>{video.duration_minutes} min</span>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Video Player Modal */}
      {selectedVideo && (
        <div className="fixed inset-0 bg-black/90 flex items-center justify-center z-50 p-4">
          <div className="relative w-full max-w-4xl">
            <button
              onClick={() => setSelectedVideo(null)}
              className="absolute -top-12 right-0 text-white hover:text-gray-300"
            >
              <X className="h-6 w-6" />
            </button>
            <div className="bg-black rounded-xl overflow-hidden">
              <ReactPlayer
                url={selectedVideo.video_url}
                playing={isPlaying}
                muted={isMuted}
                width="100%"
                height="auto"
                controls
                onProgress={({ played }) => setProgress(played * 100)}
                config={{
                  youtube: {
                    playerVars: { showinfo: 1, rel: 0, modestbranding: 1 }
                  }
                }}
              />
            </div>
            <div className="mt-4 text-white">
              <h3 className="text-xl font-bold">{selectedVideo.title}</h3>
              <p className="text-gray-300 mt-1">{selectedVideo.description}</p>
              <div className="flex items-center space-x-4 mt-3">
                <button className="flex items-center space-x-2 text-sm hover:text-primary-400">
                  <Heart className="h-4 w-4" />
                  <span>Like</span>
                </button>
                <button className="flex items-center space-x-2 text-sm hover:text-primary-400">
                  <Share2 className="h-4 w-4" />
                  <span>Share</span>
                </button>
                <button
                  onClick={() => setIsMuted(!isMuted)}
                  className="flex items-center space-x-2 text-sm hover:text-primary-400"
                >
                  {isMuted ? <VolumeX className="h-4 w-4" /> : <Volume2 className="h-4 w-4" />}
                  <span>{isMuted ? 'Unmute' : 'Mute'}</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  )
}

export default VideoLibrary
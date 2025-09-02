'use client'

import React from 'react'

export default function DebugStylesPage() {
  return (
    <div>
      <h1 style={{ color: 'red', fontSize: '24px', fontWeight: 'bold' }}>
        Debug Styles Page (Inline Styles)
      </h1>
      
      <div className="container mx-auto px-4 py-6">
        <h2 className="text-2xl font-bold text-blue-600 mb-4">
          Tailwind Classes Test
        </h2>
        
        <div className="bg-blue-100 p-4 rounded-lg mb-4">
          <p className="text-blue-800">
            If this box has blue background and rounded corners, Tailwind is working.
          </p>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-green-100 p-4 rounded">
            <h3 className="font-bold text-green-800">Grid Item 1</h3>
            <p className="text-green-600">This should be in a grid layout</p>
          </div>
          <div className="bg-purple-100 p-4 rounded">
            <h3 className="font-bold text-purple-800">Grid Item 2</h3>
            <p className="text-purple-600">This should be next to item 1 on desktop</p>
          </div>
        </div>
        
        <button className="mt-4 bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded">
          Tailwind Button
        </button>
      </div>
      

    </div>
  )
}
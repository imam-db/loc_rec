export default function TestTailwindPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-4xl font-bold text-center text-gray-900 mb-8">
          🎨 Tailwind CSS Test Page
        </h1>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
          <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-200">
            <div className="w-12 h-12 bg-blue-500 rounded-lg mb-4 flex items-center justify-center">
              <span className="text-white text-xl">🔵</span>
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Blue Card</h3>
            <p className="text-gray-600 text-sm">
              If you can see this card with proper styling, Tailwind is working correctly.
            </p>
          </div>
          
          <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-200">
            <div className="w-12 h-12 bg-green-500 rounded-lg mb-4 flex items-center justify-center">
              <span className="text-white text-xl">🟢</span>
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Green Card</h3>
            <p className="text-gray-600 text-sm">
              Grid layout, shadows, and colors should all be working.
            </p>
          </div>
          
          <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-200">
            <div className="w-12 h-12 bg-purple-500 rounded-lg mb-4 flex items-center justify-center">
              <span className="text-white text-xl">🟣</span>
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Purple Card</h3>
            <p className="text-gray-600 text-sm">
              Responsive design should work on different screen sizes.
            </p>
          </div>
        </div>
        
        <div className="bg-white rounded-xl shadow-lg p-8 mb-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Interactive Elements</h2>
          
          <div className="space-y-4">
            <button className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-3 px-6 rounded-lg transition-colors duration-200">
              Primary Button
            </button>
            
            <button className="bg-gray-200 hover:bg-gray-300 text-gray-800 font-medium py-3 px-6 rounded-lg transition-colors duration-200 ml-4">
              Secondary Button
            </button>
            
            <div className="mt-6">
              <input 
                type="text" 
                placeholder="Test input field"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
          </div>
        </div>
        
        <div className="bg-gradient-to-r from-green-400 to-blue-500 text-white rounded-xl p-8 text-center">
          <h2 className="text-2xl font-bold mb-4">✅ Tailwind CSS Status</h2>
          <p className="text-lg opacity-90">
            If you can see this gradient background and all the styling above, 
            Tailwind CSS is working perfectly!
          </p>
        </div>
      </div>
    </div>
  )
}
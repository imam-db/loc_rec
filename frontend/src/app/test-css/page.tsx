'use client'

export default function TestCSSPage() {
  return (
    <>
      <style jsx>{`
        .container {
          max-width: 800px;
          margin: 0 auto;
          padding: 20px;
          font-family: Arial, sans-serif;
        }
        .header {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          padding: 30px;
          border-radius: 10px;
          text-align: center;
          margin-bottom: 20px;
        }
        .card {
          background: white;
          border: 1px solid #ddd;
          border-radius: 8px;
          padding: 20px;
          margin-bottom: 20px;
          box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
          gap: 20px;
          margin-bottom: 20px;
        }
        .blue-card {
          background: #e3f2fd;
          border-left: 4px solid #2196f3;
        }
        .green-card {
          background: #e8f5e8;
          border-left: 4px solid #4caf50;
        }
        .red-card {
          background: #ffebee;
          border-left: 4px solid #f44336;
        }
        .button {
          background: #2196f3;
          color: white;
          border: none;
          padding: 12px 24px;
          border-radius: 6px;
          cursor: pointer;
          font-size: 16px;
          margin-right: 10px;
        }
        .button:hover {
          background: #1976d2;
        }
        .input {
          width: 100%;
          padding: 12px;
          border: 1px solid #ddd;
          border-radius: 6px;
          font-size: 16px;
          margin-top: 10px;
        }
      `}</style>
      
      <div className="container">
        <div className="header">
          <h1>🧪 CSS Test Page (Non-Tailwind)</h1>
          <p>Testing if CSS loading works at all</p>
        </div>

        <div className="card">
          <h2>CSS Status Check</h2>
          <p>If you can see styled cards, gradients, and colors below, then CSS loading works in general.</p>
        </div>

        <div className="grid">
          <div className="card blue-card">
            <h3>🔵 Blue Card</h3>
            <p>This should have a blue background and left border.</p>
          </div>
          
          <div className="card green-card">
            <h3>🟢 Green Card</h3>
            <p>This should have a green background and left border.</p>
          </div>
          
          <div className="card red-card">
            <h3>🔴 Red Card</h3>
            <p>This should have a red background and left border.</p>
          </div>
        </div>

        <div className="card">
          <h3>Interactive Elements</h3>
          <button className="button" onClick={() => alert('Button works!')}>
            Test Button
          </button>
          <button className="button" style={{background: '#4caf50'}} onClick={() => alert('Green button works!')}>
            Green Button
          </button>
          
          <input 
            className="input" 
            placeholder="Test input field"
            defaultValue="CSS styling should work here"
          />
        </div>

        <div className="card" style={{background: '#f5f5f5', textAlign: 'center'}}>
          <h3>✅ CSS Test Results</h3>
          <p>
            If you can see all the styling above (gradients, colors, cards, shadows), 
            then CSS loading works fine and the issue is specifically with Tailwind CSS compilation.
          </p>
          <p>
            If everything looks plain/unstyled, then there&apos;s a broader CSS loading issue.
          </p>
        </div>
      </div>
    </>
  )
}
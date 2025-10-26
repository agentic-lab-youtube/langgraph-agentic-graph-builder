
import React from 'react';
import Header from './components/Header';
import ImageGenerator from './components/ImageGenerator';

function App() {
  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 font-sans flex flex-col">
      <Header />
      <main className="flex-grow container mx-auto p-4 sm:p-6 lg:p-8">
        <ImageGenerator />
      </main>
    </div>
  );
}

export default App;

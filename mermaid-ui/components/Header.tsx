
import React from 'react';
import { CameraIcon } from './Icon';

const Header: React.FC = () => {
    return (
        <header className="bg-slate-900/50 backdrop-blur-sm sticky top-0 z-10">
            <div className="container mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex items-center justify-between h-16 border-b border-slate-700">
                    <div className="flex items-center gap-3">
                        <div className="p-2 bg-cyan-600 rounded-lg">
                           <CameraIcon className="w-6 h-6 text-white" />
                        </div>
                        <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-100">
                            AI Image Dashboard
                        </h1>
                    </div>
                    <span className="text-sm font-medium text-cyan-400 hidden sm:block">Powered by Gemini</span>
                </div>
            </div>
        </header>
    );
};

export default Header;

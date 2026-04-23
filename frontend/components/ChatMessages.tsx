/* components/ChatMessages.tsx */
import React from 'react';
import { ChatItem } from '../app/page';
import OracleProgress from './OracleProgress';
import OracleResultCard from './OracleResultCard';

interface ChatMessagesProps {
  items: ChatItem[];
  messagesEndRef: React.RefObject<HTMLDivElement>;
}

const ChatMessages: React.FC<ChatMessagesProps> = ({ items, messagesEndRef }) => {
  return (
    <div className="flex-1 overflow-y-auto mb-4 space-y-4">
      {items.map((item) => {
        if (item.kind === 'user') {
          return (
            <div key={`u-${item.runId}`} className="flex justify-end">
              <div className="max-w-[70%] rounded-lg py-3 px-5 bg-[#2A2A2A]">
                <p className="text-gray-200 whitespace-pre-line">{item.prompt}</p>
              </div>
            </div>
          );
        }
        if (item.kind === 'progress') {
          return (
            <div key={`p-${item.runId}`} className="flex justify-start">
              <div className="w-full max-w-[85%]">
                <OracleProgress
                  events={item.events}
                  status={item.status}
                  error={item.error}
                  startedAt={item.startedAt}
                />
              </div>
            </div>
          );
        }
        return (
          <div key={`r-${item.runId}`} className="flex justify-start">
            <div className="w-full max-w-[85%]">
              <OracleResultCard result={item.result} />
            </div>
          </div>
        );
      })}

      <div ref={messagesEndRef}></div>
    </div>
  );
};

export default ChatMessages;

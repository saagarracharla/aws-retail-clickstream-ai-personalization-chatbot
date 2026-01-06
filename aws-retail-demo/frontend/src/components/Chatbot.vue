/*
 * Copyright 2017-2017 Amazon.com, Inc. or its affiliates. All Rights Reserved.
 *
 * Licensed under the Apache License, Version 2.0 (the "License"). You may not use this file except in compliance with
 * the License. A copy of the License is located at
 *
 *     http://aws.amazon.com/apache2.0/
 *
 * or in the "license" file accompanying this file. This file is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR
 * CONDITIONS OF ANY KIND, either express or implied. See the License for the specific language governing permissions
 * and limitations under the License.
 */

<template>
  <div class="chatbot-widget">
    <!-- Chat Window -->
    <div v-if="isExpanded" class="chat-window" :class="{ 'presentation-mode': isPresentationMode }">
      <!-- Header -->
      <div class="chat-header">
        <div class="chat-header-content">
          <div class="chat-avatar">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 2C13.1 2 14 2.9 14 4C14 5.1 13.1 6 12 6C10.9 6 10 5.1 10 4C10 2.9 10.9 2 12 2ZM17 8H20C21.1 8 22 8.9 22 10V14C22 15.1 21.1 16 20 16H19V18C19 19.1 18.1 20 17 20H7C5.9 20 5 19.1 5 18V16H4C2.9 16 2 15.1 2 14V10C2 8.9 2.9 8 4 8H7V6C7 4.9 7.9 4 9 4H15C16.1 4 17 4.9 17 6V8ZM9 6V8H15V6H9ZM7 10V18H17V10H7ZM10 12H14V14H10V12Z" fill="white"/>
            </svg>
          </div>
          <div class="chat-title">
            <h3>Customer Support</h3>
            <p>We're here to help</p>
          </div>
        </div>
        <div class="header-buttons">
          <button @click="togglePresentationMode" class="presentation-button" :title="isPresentationMode ? 'Exit Presentation Mode' : 'Enter Presentation Mode'">
            <svg v-if="!isPresentationMode" width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M7 14H5V19H10V17H7V14ZM12 10H14V7H17V5H12V10ZM7 10H10V5H5V7H7V10ZM17 14V17H14V19H19V14H17Z" fill="white"/>
            </svg>
            <svg v-else width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M5 16H8V14H5V16ZM16 8V5H14V8H16ZM14 19V16H16V19H14ZM8 5V8H10V5H8ZM12 12H14V10H12V12ZM12 14V12H10V14H12Z" fill="white"/>
            </svg>
          </button>
          <button @click="toggleChat" class="close-button">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M15 5L5 15M5 5L15 15" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </button>
        </div>
      </div>

      <!-- Messages Container -->
      <div class="chat-messages" ref="messagesContainer">
        <!-- Welcome Message -->
        <div v-if="messages.length === 0" class="message bot-message">
          <div class="message-avatar">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 2C13.1 2 14 2.9 14 4C14 5.1 13.1 6 12 6C10.9 6 10 5.1 10 4C10 2.9 10.9 2 12 2ZM17 8H20C21.1 8 22 8.9 22 10V14C22 15.1 21.1 16 20 16H19V18C19 19.1 18.1 20 17 20H7C5.9 20 5 19.1 5 18V16H4C2.9 16 2 15.1 2 14V10C2 8.9 2.9 8 4 8H7V6C7 4.9 7.9 4 9 4H15C16.1 4 17 4.9 17 6V8ZM9 6V8H15V6H9ZM7 10V18H17V10H7ZM10 12H14V14H10V12Z" fill="#6366f1"/>
            </svg>
          </div>
          <div class="message-content">
            <p>Hi there! 👋 How can I help you today?</p>
            <span class="message-time">{{ getCurrentTime() }}</span>
          </div>
        </div>

        <!-- Chat Messages -->
        <div v-for="message in messages" :key="message.id" class="message" :class="message.sender === 'user' ? 'user-message' : 'bot-message'">
          <div v-if="message.sender === 'bot'" class="message-avatar">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 2C13.1 2 14 2.9 14 4C14 5.1 13.1 6 12 6C10.9 6 10 5.1 10 4C10 2.9 10.9 2 12 2ZM17 8H20C21.1 8 22 8.9 22 10V14C22 15.1 21.1 16 20 16H19V18C19 19.1 18.1 20 17 20H7C5.9 20 5 19.1 5 18V16H4C2.9 16 2 15.1 2 14V10C2 8.9 2.9 8 4 8H7V6C7 4.9 7.9 4 9 4H15C16.1 4 17 4.9 17 6V8ZM9 6V8H15V6H9ZM7 10V18H17V10H7ZM10 12H14V14H10V12Z" fill="#6366f1"/>
            </svg>
          </div>
          <div class="message-content">
            <p>{{ message.text }}</p>
            <span class="message-time">{{ message.time }}</span>
          </div>
        </div>

        <!-- Typing Indicator -->
        <div v-if="isTyping" class="message bot-message">
          <div class="message-avatar">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 2C13.1 2 14 2.9 14 4C14 5.1 13.1 6 12 6C10.9 6 10 5.1 10 4C10 2.9 10.9 2 12 2ZM17 8H20C21.1 8 22 8.9 22 10V14C22 15.1 21.1 16 20 16H19V18C19 19.1 18.1 20 17 20H7C5.9 20 5 19.1 5 18V16H4C2.9 16 2 15.1 2 14V10C2 8.9 2.9 8 4 8H7V6C7 4.9 7.9 4 9 4H15C16.1 4 17 4.9 17 6V8ZM9 6V8H15V6H9ZM7 10V18H17V10H7ZM10 12H14V14H10V12Z" fill="#6366f1"/>
            </svg>
          </div>
          <div class="message-content">
            <div class="typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        </div>
      </div>

      <!-- Input Area -->
      <div class="chat-input-area">
        <div class="input-container">
          <input
            v-model="inputText"
            @keyup.enter="sendMessage"
            @input="handleInput"
            type="text"
            placeholder="Type your message..."
            class="chat-input"
            :disabled="isTyping"
          />
          <button 
            @click="sendMessage" 
            :disabled="!inputText.trim() || isTyping"
            class="send-button"
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M2 21L23 12L2 3V10L17 12L2 14V21Z" fill="currentColor"/>
            </svg>
          </button>
        </div>
        <p class="powered-by">Powered by Bedrock</p>
      </div>
    </div>

    <!-- Chat Toggle Button -->
    <button @click="toggleChat" class="chat-toggle" :class="{ 'expanded': isExpanded }">
      <div v-if="!isExpanded" class="chat-icon">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M20 2H4C2.9 2 2 2.9 2 4V22L6 18H20C21.1 18 22 17.1 22 16V4C22 2.9 21.1 2 20 2ZM20 16H5.17L4 17.17V4H20V16ZM7 9H17V11H7V9ZM7 12H15V14H7V12Z" fill="white"/>
        </svg>
        <!-- Notification Badge -->
        <div v-if="unreadCount > 0" class="notification-badge">{{ unreadCount }}</div>
      </div>
      <div v-else class="close-icon">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M19 6.41L17.59 5L12 10.59L6.41 5L5 6.41L10.59 12L5 17.59L6.41 19L12 13.41L17.59 19L19 17.59L13.41 12L19 6.41Z" fill="white"/>
        </svg>
      </div>
    </button>
  </div>
</template>

<script>
import { mapGetters } from 'vuex';

export default {
  name: "Chatbot",
  props: ["chatbotConfig"],
  emits: ['chatResponse', 'chatComplete'],
  data() {
    return {
      isExpanded: false,
      isPresentationMode: false,
      inputText: "",
      messages: [],
      isTyping: false,
      unreadCount: 0,
      messageIdCounter: 0,
    };
  },
  computed: {
    ...mapGetters(['personalizeUserID']),
    
    userId() {
      return this.personalizeUserID;
    },
    
    options() {
      const defaults = {
        clearComplete: true,
        botTitle: "Customer Support",
        conversationModeOn: false,
        textEnabled: true
      };
      return Object.assign(defaults, this.chatbotConfig || {});
    }
  },
  methods: {
    toggleChat() {
      this.isExpanded = !this.isExpanded;
      if (this.isExpanded) {
        this.unreadCount = 0;
        this.$nextTick(() => {
          this.scrollToBottom();
          if (this.$refs.messagesContainer) {
            this.$refs.messagesContainer.querySelector('.chat-input')?.focus();
          }
        });
      } else {
        // Exit presentation mode when closing chat
        this.isPresentationMode = false;
      }
    },
    
    togglePresentationMode() {
      this.isPresentationMode = !this.isPresentationMode;
      this.$nextTick(() => {
        this.scrollToBottom();
      });
    },
    
    sendMessage() {
      if (!this.inputText.trim()) return;

      const userMessage = {
        id: this.messageIdCounter++,
        text: this.inputText.trim(),
        sender: 'user',
        time: this.getCurrentTime()
      };

      this.messages.push(userMessage);
      const messageText = this.inputText.trim();
      this.inputText = "";

      this.$nextTick(() => {
        this.scrollToBottom();
      });

      this.isTyping = true;

      fetch("https://vcjls1konl.execute-api.us-east-1.amazonaws.com/dev/ChatBot", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ 
        question: messageText,
        userID: this.userId
        }),
      })
        .then((res) => res.json())
        .then((data) => {
          this.isTyping = false;

          const botMessage = {
            id: this.messageIdCounter++,
            text: data.answer,
            sender: "bot",
            time: this.getCurrentTime(),
          };

          this.messages.push(botMessage);

          if (!this.isExpanded) {
            this.unreadCount++;
          }

          this.$nextTick(() => {
            this.scrollToBottom();
          });

          this.$emit("chatResponse", botMessage);
        })
        .catch((err) => {
          console.error(err);
          this.isTyping = false;

          const errorMsg = {
            id: this.messageIdCounter++,
            text: "Sorry, something went wrong. Please try again later.",
            sender: "bot",
            time: this.getCurrentTime(),
          };

          this.messages.push(errorMsg);
          this.scrollToBottom();
        });
    },

    
    simulateBotResponse(userMessage) {
      this.isTyping = true;
      
      // Get userId from computed property (Vuex store)
      const userId = this.userId;
      
      console.log('Sending message to chatbot API with userId:', userId); // Debug log
      
      // Make API call to your Lambda function
      this.callChatbotAPI(userMessage, userId);
    },
    
    async callChatbotAPI(userMessage, userId) {
      try {
        // Replace with your actual Lambda API endpoint
        const apiEndpoint = import.meta.env.VITE_CHATBOT_API_URL;
        
        if (!apiEndpoint || apiEndpoint === 'YOUR_LAMBDA_API_ENDPOINT_HERE') {
          throw new Error('Chatbot API endpoint not configured. Please set VITE_CHATBOT_API_URL in your .env file.');
        }
        
        console.log('Making API call to:', apiEndpoint); // Debug log
        console.log('Payload:', { message: userMessage, userId: userId }); // Debug log
        
        const response = await fetch(apiEndpoint, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            // Add any additional headers your Lambda expects
            'X-User-ID': userId,
          },
          body: JSON.stringify({
            message: userMessage,
            userId: userId,
            timestamp: new Date().toISOString(),
            // Add any other data your Lambda expects
          })
        });
        
        console.log('Response status:', response.status); // Debug log
        
        if (!response.ok) {
          const errorText = await response.text();
          console.error('API Error Response:', errorText); // Debug log
          throw new Error(`HTTP error! status: ${response.status}, message: ${errorText}`);
        }
        
        const data = await response.json();
        console.log('API Response:', data); // Debug log
        
        // Handle successful response
        this.isTyping = false;
        
        const botMessage = {
          id: this.messageIdCounter++,
          text: data.response || data.message || 'Sorry, I encountered an error processing your request.',
          sender: 'bot',
          time: this.getCurrentTime()
        };
        
        this.messages.push(botMessage);
        
        if (!this.isExpanded) {
          this.unreadCount++;
        }
        
        this.$nextTick(() => {
          this.scrollToBottom();
        });
        
        this.$emit('chatResponse', botMessage);
        
      } catch (error) {
        console.error('Chatbot API Error:', error);
        this.isTyping = false;
        
        // Show error message to user
        const errorMessage = {
          id: this.messageIdCounter++,
          text: 'Sorry, I\'m having trouble connecting right now. Please try again later.',
          sender: 'bot',
          time: this.getCurrentTime()
        };
        
        this.messages.push(errorMessage);
        
        this.$nextTick(() => {
          this.scrollToBottom();
        });
      }
    },
    
    generateBotResponse(userMessage) {
      const lowerMessage = userMessage.toLowerCase();
      
      // Simple response logic - you can replace this with actual AI/API calls
      if (lowerMessage.includes('hello') || lowerMessage.includes('hi')) {
        return "Hello! How can I assist you today?";
      } else if (lowerMessage.includes('order') || lowerMessage.includes('purchase')) {
        return "I can help you with your order. Could you please provide your order number?";
      } else if (lowerMessage.includes('return') || lowerMessage.includes('refund')) {
        return "I understand you'd like to return an item. Our return policy allows returns within 30 days. What item would you like to return?";
      } else if (lowerMessage.includes('shipping') || lowerMessage.includes('delivery')) {
        return "For shipping information, I can help you track your package or explain our delivery options. What would you like to know?";
      } else if (lowerMessage.includes('product') || lowerMessage.includes('item')) {
        return "I'd be happy to help you find the right product. What are you looking for?";
      } else if (lowerMessage.includes('thank')) {
        return "You're welcome! Is there anything else I can help you with?";
      } else if (lowerMessage.includes('bye') || lowerMessage.includes('goodbye')) {
        return "Goodbye! Feel free to reach out if you need any assistance. Have a great day!";
      } else {
        return "I understand you're asking about: \"" + userMessage + "\". Let me connect you with a specialist who can provide more detailed assistance.";
      }
    },
    
    getCurrentTime() {
      const now = new Date();
      return now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    },
    
    scrollToBottom() {
      if (this.$refs.messagesContainer) {
        this.$refs.messagesContainer.scrollTop = this.$refs.messagesContainer.scrollHeight;
      }
    },
    
    handleInput() {
      // You can add typing indicators or other real-time features here
    }
  }
};
</script>

<style scoped>
.chatbot-widget {
  position: fixed;
  bottom: 24px;
  right: 24px;
  z-index: 9999;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
}

/* Chat Toggle Button */
.chat-toggle {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 20px rgba(99, 102, 241, 0.4);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
}

.chat-toggle:hover {
  transform: scale(1.05);
  box-shadow: 0 6px 25px rgba(99, 102, 241, 0.5);
}

.chat-toggle.expanded {
  background: #ef4444;
  box-shadow: 0 4px 20px rgba(239, 68, 68, 0.4);
}

.chat-icon, .close-icon {
  position: relative;
}

.notification-badge {
  position: absolute;
  top: -8px;
  right: -8px;
  background: #ef4444;
  color: white;
  border-radius: 50%;
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  border: 2px solid white;
}

/* Chat Window */
.chat-window {
  position: absolute;
  bottom: 80px;
  right: 0;
  width: 380px;
  height: 500px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  animation: slideUp 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

/* Presentation Mode Styles */
.chat-window.presentation-mode {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 80vw;
  height: 80vh;
  max-width: 1000px;
  max-height: 700px;
  min-width: 600px;
  min-height: 500px;
  z-index: 10000;
  box-shadow: 0 25px 80px rgba(0, 0, 0, 0.3);
  border-radius: 20px;
}

/* Backdrop for presentation mode */
.chat-window.presentation-mode::before {
  content: '';
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: -1;
  backdrop-filter: blur(4px);
}

/* Adjust header for presentation mode */
.presentation-mode .chat-header {
  padding: 24px 30px;
}

.presentation-mode .chat-title h3 {
  font-size: 20px;
}

.presentation-mode .chat-title p {
  font-size: 14px;
}

.presentation-mode .chat-avatar {
  width: 48px;
  height: 48px;
}

/* Adjust messages for presentation mode */
.presentation-mode .chat-messages {
  padding: 30px;
  gap: 20px;
}

.presentation-mode .message-content {
  padding: 16px 20px;
  font-size: 16px;
  border-radius: 20px;
}

.presentation-mode .message-content p {
  font-size: 16px;
  line-height: 1.5;
}

.presentation-mode .message-time {
  font-size: 12px;
  margin-top: 6px;
}

.presentation-mode .message-avatar {
  width: 40px;
  height: 40px;
}

/* Adjust input area for presentation mode */
.presentation-mode .chat-input-area {
  padding: 30px;
}

.presentation-mode .chat-input {
  padding: 16px 20px;
  font-size: 16px;
  border-radius: 28px;
}

.presentation-mode .send-button {
  width: 48px;
  height: 48px;
}

.presentation-mode .powered-by {
  font-size: 12px;
  margin-top: 12px;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

/* Chat Header */
.chat-header {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  color: white;
  padding: 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.chat-header-content {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-buttons {
  display: flex;
  align-items: center;
  gap: 8px;
}

.presentation-button {
  background: none;
  border: none;
  color: white;
  cursor: pointer;
  padding: 8px;
  border-radius: 6px;
  transition: background-color 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}

.presentation-button:hover {
  background: rgba(255, 255, 255, 0.1);
}

.chat-avatar {
  width: 40px;
  height: 40px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.chat-title h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
}

.chat-title p {
  margin: 0;
  font-size: 12px;
  opacity: 0.8;
}

.close-button {
  background: none;
  border: none;
  color: white;
  cursor: pointer;
  padding: 8px;
  border-radius: 6px;
  transition: background-color 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}

.close-button:hover {
  background: rgba(255, 255, 255, 0.1);
}

/* Messages Container */
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  background: #f8fafc;
}

.chat-messages::-webkit-scrollbar {
  width: 4px;
}

.chat-messages::-webkit-scrollbar-track {
  background: transparent;
}

.chat-messages::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 2px;
}

/* Messages */
.message {
  display: flex;
  gap: 8px;
  max-width: 85%;
}

.user-message {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.bot-message {
  align-self: flex-start;
}

.message-avatar {
  width: 32px;
  height: 32px;
  background: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.message-content {
  background: white;
  padding: 12px 16px;
  border-radius: 18px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  position: relative;
}

.user-message .message-content {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  color: white;
}

.message-content p {
  margin: 0;
  font-size: 14px;
  line-height: 1.4;
}

.message-time {
  font-size: 11px;
  opacity: 0.6;
  display: block;
  margin-top: 4px;
}

/* Typing Indicator */
.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 8px 0;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background: #6366f1;
  border-radius: 50%;
  animation: typing 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
    opacity: 0.4;
  }
  30% {
    transform: translateY(-10px);
    opacity: 1;
  }
}

/* Input Area */
.chat-input-area {
  padding: 20px;
  background: white;
  border-top: 1px solid #e2e8f0;
}

.input-container {
  display: flex;
  gap: 8px;
  align-items: center;
}

.chat-input {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid #e2e8f0;
  border-radius: 24px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.chat-input:focus {
  border-color: #6366f1;
}

.chat-input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.send-button {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border: none;
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.send-button:hover:not(:disabled) {
  transform: scale(1.05);
}

.send-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

.powered-by {
  text-align: center;
  font-size: 11px;
  color: #64748b;
  margin: 8px 0 0 0;
}

/* Mobile Responsiveness */
@media (max-width: 480px) {
  .chat-window {
    width: calc(100vw - 48px);
    height: calc(100vh - 120px);
    bottom: 80px;
    right: 24px;
    left: 24px;
  }
  
  .chatbot-widget {
    right: 20px;
    bottom: 20px;
  }
}

/* Accessibility */
.chat-toggle:focus,
.close-button:focus,
.presentation-button:focus,
.send-button:focus {
  outline: 2px solid #6366f1;
  outline-offset: 2px;
}

.chat-input:focus {
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}
</style>

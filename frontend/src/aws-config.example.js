// AWS Cognito Configuration
// Copy this file to aws-config.js and fill in your actual values

const awsConfig = {
  Auth: {
    Cognito: {
      userPoolId: 'YOUR_USER_POOL_ID',        // e.g., 'us-east-1_XXXXXXXXX'
      userPoolClientId: 'YOUR_CLIENT_ID',     // e.g., 'xxxxxxxxxxxxxxxxxxxxxxxxxx'
      loginWith: {
        username: true,
      },
    }
  }
};

export default awsConfig;

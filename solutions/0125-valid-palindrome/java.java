class Solution {
    public boolean isPalindrome(String s) {
        String str=s.toLowerCase();
        String str1="";
        int j=0;
        for(int i=0;i<str.length();i++){
            if(str.charAt(i)<=122&&str.charAt(i)>=97||str.charAt(i)>=48&&str.charAt(i)<=57){
             str1+=str.charAt(i);
            }
        }
        int flag=0;
        for(int i=0;i<(str1.length()/2);i++){
            if(str1.charAt(i)!=str1.charAt(str1.length()-i-1)){
                flag++;
                break;

            }
        }
        System.out.print(str1+j);
        if(flag==0)
        return true;
        else
        return false;
    }
}

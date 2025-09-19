import java.util.*;
class Solution {
    public int longestPalindrome(String s) {
        int[] arr=new int[s.length()];
        for(int i=0;i<s.length();i++){
            arr[i]=(int)s.charAt(i);
        }
        Arrays.sort(arr);
        int count=0;
        int r=0;
        for(int i=1;i<arr.length;i++){
            if(arr[i]==arr[i-1]){
                arr[i]=0;
                count+=2;
            }
        else if(arr[i-1]!=0||i==arr.length-1)
        while(r<1){
            count++;
            r++;
        }
        

        }if(s.length()==1)
        count=1;
        return count;

    }
}

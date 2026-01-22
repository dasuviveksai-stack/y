class Solution {
    public String longestCommonPrefix(String[] strs) {
         String s="";
        // int x=strs[0].length();
        // for(int i=0;i<strs[i].length();i++){
        //     if(strs[0].charAt(i)==strs[1].charAt(i)&&strs[1].charAt(i)==strs[2].charAt(i))
        //         s+=strs[0].charAt(i);
        //     else
        //         break;
            
        // }
        // return s;
        int n=strs.length;
        int min=strs[0].length();
        for(int i=0;i<n;i++){
            if(strs[i].length()<min)
            min=strs[i].length();
        }
        int i=0;
        int j=0;
        while(i<min&&j<n-1){
            if(j<n-1&&strs[j].charAt(i)==strs[j+1].charAt(i))
            j++;
            else{
                break;
            }
            if(j==n-1){
                j=0;
                s+=strs[0].charAt(i);
                i++;

            }
            




        }
        if(n==1){
            s+=strs[0];
        }
        return s;
    }
}

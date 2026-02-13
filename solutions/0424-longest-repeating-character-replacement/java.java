class Solution {
    public int characterReplacement(String s, int k) {
        HashMap<Character,Integer> hm=new HashMap<>();;
        int maxocc=1;
        int maxoccchar=s.charAt(0);
        int i=0;
        int maxlen=0;
        for(int j=0;j<s.length();j++){
            char jchar=s.charAt(j);
            hm.put(jchar,hm.getOrDefault(jchar,0)+1);
            if(maxocc<hm.get(jchar)){
                maxocc=hm.get(jchar);
                maxoccchar=jchar;
            }
        
        while(((j-i+1)-maxocc)>k){
            char ichar=s.charAt(i);
            hm.put(ichar,hm.get(ichar)-1);
            
            i++;
        }
            maxlen=Math.max(maxlen,j-i+1);
       
        }
        return maxlen;

    }
}

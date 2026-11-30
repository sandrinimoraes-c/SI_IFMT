#include <stdio.h>   

#define N 7   
#define K 9   

// Nao faz parte do algoritmo, serve so para acompanhar cada etapa.
void imprimir(const char *nome, int v[], int tam) {
    printf("%s = ", nome);
    for (int i = 0; i < tam; i++)
        printf("%d ", v[i]);
    printf("\n");
}

int main(void) {
    int A[N] = {1, 4, 1, 2, 7, 5, 2};   // A = vetor de entrada (desordenado)
    int B[N];                           // B = vetor de saida (ficara ordenado)
    int C[K + 1];                       // C = vetor de contagem (posicoes 0 ate K)
    int i, j;                           // i percorre o C | j percorre o A

    imprimir("A", A, N);                

    // PASSO 1: zerar o vetor C
    for (i = 0; i <= K; i++)
        C[i] = 0;

    // PASSO 2: contar quantas vezes cada valor aparece

    for (j = 0; j < N; j++)
        C[A[j]] = C[A[j]] + 1;
    imprimir("C (contagem)", C, K + 1);

    // PASSO 3: soma acumulada

    for (i = 1; i <= K; i++)
        C[i] = C[i] + C[i - 1];
    imprimir("C (acumulado)", C, K + 1);

    // PASSO 4: posicionar cada elemento em B

    for (j = N - 1; j >= 0; j--) {
        C[A[j]] = C[A[j]] - 1;   // diminui 1: resultado = indice onde o elemento vai ficar
        B[C[A[j]]] = A[j];       // coloca o elemento em B nessa posicao
    }
    imprimir("B (ordenado)", B, N);     

    return 0;   
}

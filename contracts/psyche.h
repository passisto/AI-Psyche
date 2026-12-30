#ifndef PSYCHE_H
#define PSYCHE_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
/* Version majeure du contrat proposé. La bibliothèque Rust l'exposera. */
#define PSYCHE_ABI_VERSION 1u
uint32_t psyche_abi_version(void);
#ifdef __cplusplus
}
#endif
#endif

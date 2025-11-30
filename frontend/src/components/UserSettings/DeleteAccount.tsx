import { Container, Heading, Text } from "@chakra-ui/react"

import DeleteConfirmation from "./DeleteConfirmation"

const DeleteAccount = () => {
  return (
    <Container maxW="full">
      <Heading size="sm" py={4}>
        Удаление аккаунта
      </Heading>
      <Text>
        Безвозвратно удалить все ваши данные и всё, что связано с аккаунтом.
      </Text>
      <DeleteConfirmation />
    </Container>
  )
}
export default DeleteAccount
